from django.contrib import admin

from .models import Expense, MonthlyBudget


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ["title", "amount", "category", "payment_method", "date", "user"]
    list_filter = ["category", "payment_method", "date"]
    search_fields = ["title", "note", "user__username"]


@admin.register(MonthlyBudget)
class MonthlyBudgetAdmin(admin.ModelAdmin):
    list_display = ["user", "year", "month", "amount"]
    list_filter = ["year", "month"]
