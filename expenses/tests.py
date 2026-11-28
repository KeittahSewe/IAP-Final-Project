from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone


class FormTests(TestCase):
    def setUp(self):
        self.today = timezone.localdate()

    def expense_data(self, **overrides):
        data = {
            "title": "Lunch",
            "amount": "250",
            "category": "FOOD",
            "payment_method": "MPESA",
            "date": self.today.isoformat(),
            "note": "",
        }
        data.update(overrides)
        return data

    def test_pages_load(self):
        for name in ["dashboard", "expense_list", "expense_add", "budget"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_add_expense_shows_in_list(self):
        response = self.client.post(reverse("expense_add"), self.expense_data())
        self.assertRedirects(response, reverse("expense_list"))
        self.assertContains(self.client.get(reverse("expense_list")), "Lunch")

    def test_invalid_amount_rejected(self):
        response = self.client.post(reverse("expense_add"), self.expense_data(amount="0"))
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("expenses", self.client.session)

    def test_future_date_rejected(self):
        tomorrow = (self.today + timedelta(days=1)).isoformat()
        response = self.client.post(reverse("expense_add"), self.expense_data(date=tomorrow))
        self.assertContains(response, "in the future")

    def test_budget_and_over_budget_warning(self):
        self.client.post(reverse("budget"), {"amount": "200"})
        self.client.post(reverse("expense_add"), self.expense_data())
        self.assertContains(self.client.get(reverse("dashboard")), "Over budget by")
