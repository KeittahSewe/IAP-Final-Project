from decimal import Decimal

from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q, Sum
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import BudgetForm, ExpenseFilterForm, ExpenseForm
from .models import Expense, MonthlyBudget


def month_summary(year, month):
    """Totals for one month, worked out by the database."""
    qs = Expense.objects.filter(date__year=year, date__month=month)
    total = qs.aggregate(total=Sum("amount"))["total"] or Decimal("0")

    labels = dict(Expense.Category.choices)
    by_category = [
        {"category": labels[row["category"]], "code": row["category"], "total": row["total"]}
        for row in qs.values("category").annotate(total=Sum("amount")).order_by("-total")
    ]

    budget = MonthlyBudget.objects.filter(year=year, month=month).first()
    budget_amount = budget.amount if budget else None
    remaining = budget_amount - total if budget_amount is not None else None
    return {
        "year": year,
        "month": month,
        "total": total,
        "budget": budget_amount,
        "remaining": remaining,
        "percent_used": min(int(total / budget_amount * 100), 100) if budget_amount else None,
        "over_budget": remaining is not None and remaining < 0,
        "by_category": by_category,
        "count": qs.count(),
    }


def dashboard(request):
    today = timezone.localdate()
    summary = month_summary(today.year, today.month)

    biggest = max((c["total"] for c in summary["by_category"]), default=0)
    for c in summary["by_category"]:
        c["width"] = int(c["total"] / biggest * 100) if biggest else 0

    return render(
        request,
        "expenses/dashboard.html",
        {"summary": summary, "recent": Expense.objects.all()[:5], "month_name": today.strftime("%B %Y")},
    )


def set_budget(request):
    today = timezone.localdate()
    budget = MonthlyBudget.objects.filter(year=today.year, month=today.month).first()

    if request.method == "POST":
        form = BudgetForm(request.POST)
        if form.is_valid():
            MonthlyBudget.objects.update_or_create(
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


class ExpenseListView(ListView):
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


class ExpenseCreateView(SuccessMessageMixin, CreateView):
    model = Expense
    form_class = ExpenseForm
    template_name = "expenses/expense_form.html"
    success_url = reverse_lazy("expense_list")
    success_message = "Expense added."


class ExpenseUpdateView(SuccessMessageMixin, UpdateView):
    model = Expense
    form_class = ExpenseForm
    template_name = "expenses/expense_form.html"
    success_url = reverse_lazy("expense_list")
    success_message = "Expense updated."


class ExpenseDeleteView(DeleteView):
    model = Expense
    template_name = "expenses/expense_confirm_delete.html"
    success_url = reverse_lazy("expense_list")

    def form_valid(self, form):
        messages.success(self.request, "Expense deleted.")
        return super().form_valid(form)
