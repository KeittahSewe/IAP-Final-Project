"""
PesaTrack, command-line version (Phase 2: Python).

The same idea as the web app, written in plain Python first:
record expenses, set a monthly budget and see a summary.
Data is saved to a JSON file so it survives between runs.
"""

import json
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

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


@dataclass
class Expense:
    title: str
    amount: float
    category: str = "FOOD"
    payment_method: str = "MPESA"
    date: str = field(default_factory=lambda: date.today().isoformat())
    note: str = ""

    def __post_init__(self):
        if not self.title.strip():
            raise ValueError("Title can't be empty")
        if self.amount <= 0:
            raise ValueError("Amount must be more than zero")
        if self.category not in CATEGORIES:
            raise ValueError(f"Unknown category: {self.category}")
        if self.payment_method not in PAYMENT_METHODS:
            raise ValueError(f"Unknown payment method: {self.payment_method}")
        if date.fromisoformat(self.date) > date.today():
            raise ValueError("You can't record an expense in the future")


class ExpenseTracker:
    def __init__(self, budget=0.0):
        self.budget = budget
        self.expenses = []

    def add(self, expense):
        self.expenses.append(expense)

    def remove(self, index):
        return self.expenses.pop(index)

    def for_month(self, year, month):
        prefix = f"{year:04d}-{month:02d}"
        return [e for e in self.expenses if e.date.startswith(prefix)]

    def total(self, expenses=None):
        expenses = self.expenses if expenses is None else expenses
        return round(sum(e.amount for e in expenses), 2)

    def by_category(self, expenses=None):
        expenses = self.expenses if expenses is None else expenses
        totals = {}
        for e in expenses:
            totals[e.category] = totals.get(e.category, 0) + e.amount
        # biggest category first
        return dict(sorted(totals.items(), key=lambda item: item[1], reverse=True))

    def remaining(self, expenses=None):
        return round(self.budget - self.total(expenses), 2)

    def save(self, path):
        data = {"budget": self.budget, "expenses": [asdict(e) for e in self.expenses]}
        Path(path).write_text(json.dumps(data, indent=2))

    @classmethod
    def load(cls, path):
        path = Path(path)
        if not path.exists():
            return cls()
        data = json.loads(path.read_text())
        tracker = cls(budget=data.get("budget", 0))
        tracker.expenses = [Expense(**e) for e in data.get("expenses", [])]
        return tracker


# ---------- command-line menu ----------

DATA_FILE = Path(__file__).with_name("expenses.json")


def pick(options, prompt):
    keys = list(options)
    for i, key in enumerate(keys, start=1):
        print(f"  {i}. {options[key]}")
    while True:
        choice = input(prompt).strip()
        if choice.isdigit() and 1 <= int(choice) <= len(keys):
            return keys[int(choice) - 1]
        print("Please type one of the numbers above.")


def show_summary(tracker):
    today = date.today()
    month = tracker.for_month(today.year, today.month)
    print(f"\n{today:%B %Y}")
    print(f"Spent:     KES {tracker.total(month):,.2f}")
    if tracker.budget:
        left = tracker.remaining(month)
        label = "Remaining" if left >= 0 else "OVER BUDGET BY"
        print(f"Budget:    KES {tracker.budget:,.2f}")
        print(f"{label}: KES {abs(left):,.2f}")
    for code, amount in tracker.by_category(month).items():
        print(f"  {CATEGORIES[code]:<32} KES {amount:,.2f}")


def main():
    tracker = ExpenseTracker.load(DATA_FILE)
    menu = {
        "1": "Add expense",
        "2": "List expenses",
        "3": "Delete expense",
        "4": "Set monthly budget",
        "5": "Summary",
        "6": "Save and quit",
    }

    while True:
        print("\n--- PesaTrack ---")
        for key, label in menu.items():
            print(f"{key}. {label}")
        choice = input("Choose: ").strip()

        try:
            if choice == "1":
                title = input("Title: ")
                amount = float(input("Amount (KES): "))
                category = pick(CATEGORIES, "Category number: ")
                method = pick(PAYMENT_METHODS, "Paid with: ")
                tracker.add(Expense(title, amount, category, method))
                print("Added.")
            elif choice == "2":
                if not tracker.expenses:
                    print("No expenses yet.")
                for i, e in enumerate(tracker.expenses, start=1):
                    print(
                        f"{i}. {e.date}  {e.title:<25} KES {e.amount:>10,.2f}  {CATEGORIES[e.category]}"
                    )
            elif choice == "3":
                index = int(input("Number to delete: ")) - 1
                removed = tracker.remove(index)
                print(f"Deleted {removed.title}.")
            elif choice == "4":
                tracker.budget = float(input("Budget for this month (KES): "))
            elif choice == "5":
                show_summary(tracker)
            elif choice == "6":
                tracker.save(DATA_FILE)
                print("Saved. Bye!")
                break
            else:
                print("Please choose 1 to 6.")
        except (ValueError, IndexError) as error:
            print(f"Error: {error}")


if __name__ == "__main__":
    main()
