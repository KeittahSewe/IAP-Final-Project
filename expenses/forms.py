from django import forms
from django.utils import timezone

CATEGORY_CHOICES = [
    ("FOOD", "Food"),
    ("TRANSPORT", "Transport"),
    ("RENT", "Rent / Hostel"),
    ("AIRTIME", "Airtime & Data"),
    ("SCHOOL", "School (books, printing, fees)"),
    ("PERSONAL", "Personal care"),
    ("FUN", "Entertainment"),
    ("OTHER", "Other"),
]
PAYMENT_CHOICES = [("MPESA", "M-Pesa"), ("CASH", "Cash"), ("CARD", "Card")]


class ExpenseForm(forms.Form):
    title = forms.CharField(max_length=100)
    amount = forms.DecimalField(
        label="Amount (KES)", min_value=1, max_digits=10, decimal_places=2,
        widget=forms.NumberInput(attrs={"step": "0.01", "min": "1"}),
    )
    category = forms.ChoiceField(choices=CATEGORY_CHOICES)
    payment_method = forms.ChoiceField(choices=PAYMENT_CHOICES)
    date = forms.DateField(initial=timezone.localdate, widget=forms.DateInput(attrs={"type": "date"}))
    note = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows": 3}))

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date > timezone.localdate():
            raise forms.ValidationError("You can't record an expense in the future.")
        return date


class BudgetForm(forms.Form):
    amount = forms.DecimalField(
        label="Budget for this month (KES)", min_value=1, max_digits=10, decimal_places=2
    )
