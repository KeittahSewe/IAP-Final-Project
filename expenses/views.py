from decimal import Decimal

from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, ListView

from .forms import BudgetForm, ExpenseForm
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
    template_name = "expenses/expense_list.html"


class ExpenseCreateView(SuccessMessageMixin, CreateView):
    model = Expense
    form_class = ExpenseForm
    template_name = "expenses/expense_form.html"
    success_url = reverse_lazy("expense_list")
    success_message = "Expense added."
