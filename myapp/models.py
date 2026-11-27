from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Expense(models.Model):
    class LastAction(models.TextChoices):
        ADDED = 'added', 'Added'
        EDITED = 'edited', 'Edited'

    class Category(models.TextChoices):
        FOOD = 'Food', 'Food'
        TRANSPORT = 'Transport', 'Transport'
        SHOPPING = 'Shopping', 'Shopping'
        BILLS = 'Bills', 'Bills'
        ENTERTAINMENT = 'Entertainment', 'Entertainment'
        OTHER = 'Other', 'Other'

    title = models.CharField(max_length=120)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])
    category = models.CharField(max_length=32, choices=Category.choices, default=Category.OTHER)
    date = models.DateField(default=timezone.localdate)
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_action = models.CharField(max_length=6, choices=LastAction.choices, default=LastAction.ADDED)

    class Meta:
        ordering = ['-date', '-created_at']
        indexes = [models.Index(fields=['date', 'category'])]

    def __str__(self):
        return self.title
