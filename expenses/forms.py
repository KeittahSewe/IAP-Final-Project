from django import forms
from django.utils import timezone

from .models import Expense


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ["title", "amount", "category", "payment_method", "date", "note"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "note": forms.Textarea(attrs={"rows": 3}),
            "amount": forms.NumberInput(attrs={"step": "0.01", "min": "1"}),
        }
        labels = {"amount": "Amount (KES)"}

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date > timezone.localdate():
            raise forms.ValidationError("You can't record an expense in the future.")
        return date


class BudgetForm(forms.Form):
    amount = forms.DecimalField(
        label="Budget for this month (KES)", min_value=1, max_digits=10, decimal_places=2
    )
