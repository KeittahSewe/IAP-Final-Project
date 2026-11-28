from django.test import TestCase
from django.urls import reverse


class PageTests(TestCase):
    def test_dashboard_loads(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Spending by category")

    def test_expense_list_loads(self):
        response = self.client.get(reverse("expense_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Lunch at cafeteria")
