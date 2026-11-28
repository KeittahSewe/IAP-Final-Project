from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Expense, MonthlyBudget


class ExpenseTests(TestCase):
    def setUp(self):
        self.today = timezone.localdate()
        Expense.objects.create(title="Lunch", amount=Decimal("250"), category="FOOD")
        Expense.objects.create(title="Matatu fare", amount=Decimal("100"), category="TRANSPORT")

    def expense_data(self, **overrides):
        data = {
            "title": "Printing",
            "amount": "50",
            "category": "SCHOOL",
            "payment_method": "CASH",
            "date": self.today.isoformat(),
            "note": "",
        }
        data.update(overrides)
        return data

    def test_pages_load(self):
        for name in ["dashboard", "expense_list", "expense_add", "budget"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_add_expense_saves_to_database(self):
        response = self.client.post(reverse("expense_add"), self.expense_data())
        self.assertRedirects(response, reverse("expense_list"))
        self.assertTrue(Expense.objects.filter(title="Printing").exists())

    def test_future_date_rejected(self):
        tomorrow = (self.today + timedelta(days=1)).isoformat()
        self.client.post(reverse("expense_add"), self.expense_data(date=tomorrow))
        self.assertFalse(Expense.objects.filter(title="Printing").exists())

    def test_list_shows_expenses(self):
        response = self.client.get(reverse("expense_list"))
        self.assertContains(response, "Lunch")
        self.assertContains(response, "Matatu fare")

    def test_budget_saved_once_per_month(self):
        self.client.post(reverse("budget"), {"amount": "300"})
        self.client.post(reverse("budget"), {"amount": "500"})
        self.assertEqual(MonthlyBudget.objects.count(), 1)
        self.assertEqual(MonthlyBudget.objects.get().amount, Decimal("500"))

    def test_dashboard_totals(self):
        self.client.post(reverse("budget"), {"amount": "300"})
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "350.00")
        self.assertContains(response, "Over budget by")

    def test_edit_expense(self):
        lunch = Expense.objects.get(title="Lunch")
        self.client.post(
            reverse("expense_edit", args=[lunch.pk]),
            self.expense_data(title="Lunch and soda", amount="300", category="FOOD"),
        )
        lunch.refresh_from_db()
        self.assertEqual(lunch.title, "Lunch and soda")
        self.assertEqual(lunch.amount, Decimal("300"))

    def test_delete_expense(self):
        lunch = Expense.objects.get(title="Lunch")
        self.assertEqual(self.client.get(reverse("expense_delete", args=[lunch.pk])).status_code, 200)
        self.client.post(reverse("expense_delete", args=[lunch.pk]))
        self.assertFalse(Expense.objects.filter(pk=lunch.pk).exists())

    def test_edit_missing_expense_is_404(self):
        self.assertEqual(self.client.get(reverse("expense_edit", args=[9999])).status_code, 404)

    def test_search_and_filter(self):
        response = self.client.get(reverse("expense_list"), {"category": "TRANSPORT"})
        self.assertContains(response, "Matatu fare")
        self.assertNotContains(response, "Lunch")

        response = self.client.get(reverse("expense_list"), {"q": "lunch"})
        self.assertContains(response, "Lunch")
        self.assertNotContains(response, "Matatu fare")
