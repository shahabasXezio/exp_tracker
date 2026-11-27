from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal
from .models import Expense


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'amount', 'category', 'date', 'note']
        labels = {'amount': 'Amount (₹)'}
        error_messages = {
            'amount': {
                'invalid': 'Enter a valid amount in rupees.',
                'min_value': 'Amount must be at least ₹0.01.',
                'max_value': 'Amount is above the supported limit.',
                'max_digits': 'Amount cannot exceed ₹9,999,999,999.99.',
                'max_whole_digits': 'Amount cannot exceed ₹9,999,999,999.99.',
                'max_decimal_places': 'Use no more than 2 decimal places.',
            },
        }
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Weekly groceries', 'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'placeholder': '0.00', 'min': '0.01', 'max': '9999999999.99', 'step': '0.01', 'class': 'form-control', 'inputmode': 'decimal'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'note': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Add a little context (optional)', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['date'].widget.attrs['max'] = timezone.localdate().isoformat()

    def clean_title(self):
        title = self.cleaned_data['title'].strip()
        if not title:
            raise ValidationError('Enter an expense title.')
        return title

    def clean_amount(self):
        amount = self.cleaned_data['amount']
        if amount < Decimal('0.01'):
            raise ValidationError('Amount must be at least ₹0.01.')
        if amount > Decimal('9999999999.99'):
            raise ValidationError('Amount cannot exceed ₹9,999,999,999.99.')
        return amount

    def clean_date(self):
        expense_date = self.cleaned_data['date']
        if expense_date > timezone.localdate():
            raise ValidationError('Expense date cannot be in the future.')
        return expense_date
