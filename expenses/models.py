from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Expense(models.Model):
    class Category(models.TextChoices):
        FOOD = "FOOD", "Food"
        TRANSPORT = "TRANSPORT", "Transport"
        RENT = "RENT", "Rent / Hostel"
        AIRTIME = "AIRTIME", "Airtime & Data"
        SCHOOL = "SCHOOL", "School (books, printing, fees)"
        PERSONAL = "PERSONAL", "Personal care"
        FUN = "FUN", "Entertainment"
        OTHER = "OTHER", "Other"

    class PaymentMethod(models.TextChoices):
        MPESA = "MPESA", "M-Pesa"
        CASH = "CASH", "Cash"
        CARD = "CARD", "Card"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="expenses"
    )
    title = models.CharField(max_length=100)
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(1)]
    )
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.FOOD)
    payment_method = models.CharField(
        max_length=10, choices=PaymentMethod.choices, default=PaymentMethod.MPESA
    )
    date = models.DateField(default=timezone.localdate)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"{self.title} (KES {self.amount})"


class MonthlyBudget(models.Model):
    """How much a student plans to spend in a given month."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budgets"
    )
    year = models.PositiveIntegerField()
    month = models.PositiveSmallIntegerField()
    amount = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(1)]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "year", "month"], name="one_budget_per_month")
        ]

    def __str__(self):
        return f"{self.user} {self.month}/{self.year}: KES {self.amount}"
