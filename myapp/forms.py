from django import forms
from .models import Expense


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'amount', 'category', 'date', 'note']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Weekly groceries', 'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'placeholder': '0.00', 'min': '0.01', 'step': '0.01', 'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'note': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Add a little context (optional)', 'class': 'form-control'}),
        }
