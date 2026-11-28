from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import CATEGORY_CHOICES, PAYMENT_CHOICES, BudgetForm, ExpenseForm

CATEGORY_LABELS = dict(CATEGORY_CHOICES)
PAYMENT_LABELS = dict(PAYMENT_CHOICES)


class SessionExpense:
    """An expense stored in the browser session (until we have a database)."""

    def __init__(self, data):
        self.title = data["title"]
        self.amount = Decimal(data["amount"])
        self.category = data["category"]
        self.payment_method = data["payment_method"]
        self.date = date.fromisoformat(data["date"])
        self.note = data.get("note", "")

    def get_category_display(self):
        return CATEGORY_LABELS[self.category]

    def get_payment_method_display(self):
        return PAYMENT_LABELS[self.payment_method]


def get_expenses(request):
    expenses = [SessionExpense(d) for d in request.session.get("expenses", [])]
    return sorted(expenses, key=lambda e: e.date, reverse=True)


def month_summary(request, year, month):
    expenses = [e for e in get_expenses(request) if e.date.year == year and e.date.month == month]
    total = sum((e.amount for e in expenses), Decimal("0"))

    totals = {}
    for e in expenses:
        totals[e.category] = totals.get(e.category, Decimal("0")) + e.amount
    by_category = [
        {"category": CATEGORY_LABELS[code], "code": code, "total": amount}
        for code, amount in sorted(totals.items(), key=lambda item: item[1], reverse=True)
    ]

    budget = request.session.get("budget")
    budget = Decimal(budget) if budget else None
    remaining = budget - total if budget is not None else None
    return {
        "total": total,
        "budget": budget,
        "remaining": remaining,
        "percent_used": min(int(total / budget * 100), 100) if budget else None,
        "over_budget": remaining is not None and remaining < 0,
        "by_category": by_category,
        "count": len(expenses),
    }


def dashboard(request):
    today = timezone.localdate()
    summary = month_summary(request, today.year, today.month)

    biggest = max((c["total"] for c in summary["by_category"]), default=0)
    for c in summary["by_category"]:
        c["width"] = int(c["total"] / biggest * 100) if biggest else 0

    return render(
        request,
        "expenses/dashboard.html",
        {"summary": summary, "recent": get_expenses(request)[:5], "month_name": today.strftime("%B %Y")},
    )


def expense_list(request):
    return render(request, "expenses/expense_list.html", {"expenses": get_expenses(request)})


def expense_add(request):
    if request.method == "POST":
        form = ExpenseForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            saved = request.session.get("expenses", [])
            saved.append(
                {
                    "title": data["title"],
                    "amount": str(data["amount"]),
                    "category": data["category"],
                    "payment_method": data["payment_method"],
                    "date": data["date"].isoformat(),
                    "note": data["note"],
                }
            )
            request.session["expenses"] = saved
            messages.success(request, "Expense added.")
            return redirect("expense_list")
    else:
        form = ExpenseForm()
    return render(request, "expenses/expense_form.html", {"form": form})


def set_budget(request):
    today = timezone.localdate()
    if request.method == "POST":
        form = BudgetForm(request.POST)
        if form.is_valid():
            request.session["budget"] = str(form.cleaned_data["amount"])
            messages.success(request, "Budget saved.")
            return redirect("dashboard")
    else:
        form = BudgetForm(initial={"amount": request.session.get("budget")})
    return render(
        request, "expenses/budget_form.html", {"form": form, "month_name": today.strftime("%B %Y")}
    )
