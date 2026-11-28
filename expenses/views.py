from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import BudgetForm, ExpenseFilterForm, ExpenseForm, SignUpForm
from .models import Expense, MonthlyBudget


# ---------- helpers ----------

def month_summary(user, year, month):
    """Totals for one user in one month. Used by the dashboard and the API."""
    qs = Expense.objects.filter(user=user, date__year=year, date__month=month)
    total = qs.aggregate(total=Sum("amount"))["total"] or Decimal("0")

    labels = dict(Expense.Category.choices)
    by_category = [
        {"category": labels[row["category"]], "code": row["category"], "total": row["total"]}
        for row in qs.values("category").annotate(total=Sum("amount")).order_by("-total")
    ]

    budget = MonthlyBudget.objects.filter(user=user, year=year, month=month).first()
    budget_amount = budget.amount if budget else None
    remaining = budget_amount - total if budget_amount is not None else None
    percent_used = (
        min(int(total / budget_amount * 100), 100) if budget_amount else None
    )

    return {
        "year": year,
        "month": month,
        "total": total,
        "budget": budget_amount,
        "remaining": remaining,
        "percent_used": percent_used,
        "over_budget": remaining is not None and remaining < 0,
        "by_category": by_category,
        "count": qs.count(),
    }


# ---------- accounts ----------

def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to PesaTrack! Start by setting a budget for this month.")
            return redirect("budget")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})


# ---------- dashboard & budget ----------

@login_required
def dashboard(request):
    today = timezone.localdate()
    summary = month_summary(request.user, today.year, today.month)
    recent = Expense.objects.filter(user=request.user)[:5]

    # Bar widths for the category chart, relative to the biggest category
    biggest = max((c["total"] for c in summary["by_category"]), default=0)
    for c in summary["by_category"]:
        c["width"] = int(c["total"] / biggest * 100) if biggest else 0

    return render(
        request,
        "expenses/dashboard.html",
        {"summary": summary, "recent": recent, "month_name": today.strftime("%B %Y")},
    )


@login_required
def set_budget(request):
    today = timezone.localdate()
    budget = MonthlyBudget.objects.filter(
        user=request.user, year=today.year, month=today.month
    ).first()

    if request.method == "POST":
        form = BudgetForm(request.POST)
        if form.is_valid():
            MonthlyBudget.objects.update_or_create(
                user=request.user,
                year=today.year,
                month=today.month,
                defaults={"amount": form.cleaned_data["amount"]},
            )
            messages.success(request, "Budget saved.")
            return redirect("dashboard")
    else:
        form = BudgetForm(initial={"amount": budget.amount if budget else None})

    return render(
        request, "expenses/budget_form.html", {"form": form, "month_name": today.strftime("%B %Y")}
    )


# ---------- expense CRUD ----------

class UserExpenseMixin(LoginRequiredMixin):
    """Every query is limited to the logged-in user's own expenses."""

    def get_queryset(self):
        return Expense.objects.filter(user=self.request.user)


class ExpenseListView(UserExpenseMixin, ListView):
    model = Expense
    paginate_by = 10
    template_name = "expenses/expense_list.html"

    def get_queryset(self):
        qs = super().get_queryset()
        self.filter_form = ExpenseFilterForm(self.request.GET or None)
        if self.filter_form.is_valid():
            q = self.filter_form.cleaned_data.get("q")
            category = self.filter_form.cleaned_data.get("category")
            month = self.filter_form.cleaned_data.get("month")
            if q:
                qs = qs.filter(Q(title__icontains=q) | Q(note__icontains=q))
            if category:
                qs = qs.filter(category=category)
            if month:
                try:
                    year, mon = (int(part) for part in month.split("-"))
                    qs = qs.filter(date__year=year, date__month=mon)
                except ValueError:
                    pass
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter_form
        context["filtered_total"] = (
            self.object_list.aggregate(total=Sum("amount"))["total"] or 0
        )
        params = self.request.GET.copy()
        params.pop("page", None)
        context["querystring"] = params.urlencode()
        return context


class ExpenseCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = Expense
    form_class = ExpenseForm
    template_name = "expenses/expense_form.html"
    success_url = reverse_lazy("expense_list")
    success_message = "Expense added."

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class ExpenseUpdateView(UserExpenseMixin, SuccessMessageMixin, UpdateView):
    model = Expense
    form_class = ExpenseForm
    template_name = "expenses/expense_form.html"
    success_url = reverse_lazy("expense_list")
    success_message = "Expense updated."


class ExpenseDeleteView(UserExpenseMixin, DeleteView):
    model = Expense
    template_name = "expenses/expense_confirm_delete.html"
    success_url = reverse_lazy("expense_list")

    def form_valid(self, form):
        messages.success(self.request, "Expense deleted.")
        return super().form_valid(form)


# ---------- JSON API ----------

def api_login_required(view):
    """Like login_required, but answers with JSON 401 instead of a redirect."""

    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Authentication required"}, status=401)
        return view(request, *args, **kwargs)

    return wrapper


def _parse_month(request):
    today = timezone.localdate()
    try:
        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))
        date(year, month, 1)  # raises ValueError for a bad month
        return year, month
    except ValueError:
        return None


@api_login_required
def api_expenses(request):
    parsed = _parse_month(request)
    if parsed is None:
        return JsonResponse({"error": "Invalid year or month"}, status=400)
    year, month = parsed
    qs = Expense.objects.filter(user=request.user, date__year=year, date__month=month)
    data = [
        {
            "id": e.id,
            "title": e.title,
            "amount": f"{e.amount:.2f}",
            "category": e.category,
            "payment_method": e.payment_method,
            "date": e.date.isoformat(),
            "note": e.note,
        }
        for e in qs
    ]
    return JsonResponse({"year": year, "month": month, "expenses": data})


@api_login_required
def api_summary(request):
    parsed = _parse_month(request)
    if parsed is None:
        return JsonResponse({"error": "Invalid year or month"}, status=400)
    s = month_summary(request.user, *parsed)
    to_str = lambda v: f"{v:.2f}" if v is not None else None  # noqa: E731
    return JsonResponse(
        {
            "year": s["year"],
            "month": s["month"],
            "total": to_str(s["total"]),
            "budget": to_str(s["budget"]),
            "remaining": to_str(s["remaining"]),
            "over_budget": s["over_budget"],
            "expense_count": s["count"],
            "by_category": [
                {"category": c["code"], "label": c["category"], "total": to_str(c["total"])}
                for c in s["by_category"]
            ],
        }
    )
