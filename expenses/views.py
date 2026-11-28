from datetime import date, timedelta

from django.shortcuts import render

CATEGORIES = {
    "FOOD": "Food",
    "TRANSPORT": "Transport",
    "RENT": "Rent / Hostel",
    "AIRTIME": "Airtime & Data",
    "SCHOOL": "School (books, printing, fees)",
    "PERSONAL": "Personal care",
    "FUN": "Entertainment",
    "OTHER": "Other",
}
PAYMENT_METHODS = {"MPESA": "M-Pesa", "CASH": "Cash", "CARD": "Card"}

SAMPLE_BUDGET = 8000


def sample_expenses():
    """Hard-coded data so the pages have something to show before there's a database."""
    today = date.today()
    rows = [
        ("Lunch at cafeteria", 250, "FOOD", "MPESA", 0),
        ("Matatu to town", 100, "TRANSPORT", "CASH", 1),
        ("Safaricom data bundle", 99, "AIRTIME", "MPESA", 2),
        ("Printing notes", 60, "SCHOOL", "CASH", 3),
        ("Groceries", 1200, "FOOD", "MPESA", 4),
    ]
    return [
        {
            "title": title,
            "amount": amount,
            "category": CATEGORIES[cat],
            "payment_method": PAYMENT_METHODS[method],
            "date": today - timedelta(days=days_ago),
        }
        for title, amount, cat, method, days_ago in rows
    ]


def dashboard(request):
    expenses = sample_expenses()
    total = sum(e["amount"] for e in expenses)

    totals = {}
    for e in expenses:
        totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
    biggest = max(totals.values(), default=0)
    by_category = [
        {"category": name, "total": amount, "width": int(amount / biggest * 100)}
        for name, amount in sorted(totals.items(), key=lambda item: item[1], reverse=True)
    ]

    context = {
        "month_name": date.today().strftime("%B %Y"),
        "total": total,
        "count": len(expenses),
        "budget": SAMPLE_BUDGET,
        "remaining": SAMPLE_BUDGET - total,
        "percent_used": min(int(total / SAMPLE_BUDGET * 100), 100),
        "by_category": by_category,
        "recent": expenses[:5],
    }
    return render(request, "expenses/dashboard.html", context)


def expense_list(request):
    return render(request, "expenses/expense_list.html", {"expenses": sample_expenses()})
