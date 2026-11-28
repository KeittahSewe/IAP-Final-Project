from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Expense, MonthlyBudget


class AuthTests(TestCase):
    def setUp(self):
        self.today = timezone.localdate()
        self.alice = User.objects.create_user("alice", password="StrongPass!234")
        self.bob = User.objects.create_user("bob", password="StrongPass!234")
        self.lunch = Expense.objects.create(
            user=self.alice, title="Lunch", amount=Decimal("250"), category="FOOD"
        )
        self.fare = Expense.objects.create(
            user=self.alice, title="Matatu fare", amount=Decimal("100"), category="TRANSPORT"
        )
        self.bob_expense = Expense.objects.create(
            user=self.bob, title="Bob's data bundle", amount=Decimal("99"), category="AIRTIME"
        )

    def test_pages_need_login(self):
        for name in ["dashboard", "expense_list", "expense_add", "budget"]:
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302, name)

    def test_signup_logs_user_in(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "carol",
                "email": "carol@example.com",
                "password1": "StrongPass!234",
                "password2": "StrongPass!234",
            },
        )
        self.assertRedirects(response, reverse("budget"))
        self.assertTrue(User.objects.filter(username="carol").exists())

    def test_add_expense(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("expense_add"),
            {
                "title": "Printing",
                "amount": "50",
                "category": "SCHOOL",
                "payment_method": "CASH",
                "date": self.today.isoformat(),
                "note": "",
            },
        )
        self.assertRedirects(response, reverse("expense_list"))
        self.assertTrue(Expense.objects.filter(user=self.alice, title="Printing").exists())

    def test_future_date_rejected(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("expense_add"),
            {
                "title": "Future",
                "amount": "50",
                "category": "FOOD",
                "payment_method": "CASH",
                "date": (self.today + timedelta(days=3)).isoformat(),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Expense.objects.filter(title="Future").exists())

    def test_edit_and_delete_own_expense(self):
        self.client.force_login(self.alice)
        self.client.post(
            reverse("expense_edit", args=[self.lunch.pk]),
            {
                "title": "Lunch and soda",
                "amount": "300",
                "category": "FOOD",
                "payment_method": "MPESA",
                "date": self.today.isoformat(),
            },
        )
        self.lunch.refresh_from_db()
        self.assertEqual(self.lunch.amount, Decimal("300"))

        self.client.post(reverse("expense_delete", args=[self.lunch.pk]))
        self.assertFalse(Expense.objects.filter(pk=self.lunch.pk).exists())

    def test_list_only_shows_own_expenses_and_filters(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("expense_list"))
        self.assertContains(response, "Lunch")
        self.assertNotContains(response, "Bob&#x27;s data bundle")

        response = self.client.get(reverse("expense_list"), {"category": "TRANSPORT"})
        self.assertContains(response, "Matatu fare")
        self.assertNotContains(response, "Lunch")

    def test_budget_and_dashboard(self):
        self.client.force_login(self.alice)
        self.client.post(reverse("budget"), {"amount": "300"})
        budget = MonthlyBudget.objects.get(user=self.alice)
        self.assertEqual(budget.amount, Decimal("300"))

        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Over budget by")  # 350 spent vs 300 budget

    def test_logout(self):
        self.client.force_login(self.alice)
        self.client.post(reverse("logout"))
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)
