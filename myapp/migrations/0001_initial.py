# Generated for the initial expense tracker schema.
import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Expense',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=120)),
                ('amount', models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(0.01)])),
                ('category', models.CharField(choices=[('Food & dining', 'Food & dining'), ('Transport', 'Transport'), ('Shopping', 'Shopping'), ('Bills & utilities', 'Bills & utilities'), ('Health', 'Health'), ('Entertainment', 'Entertainment'), ('Travel', 'Travel'), ('Other', 'Other')], default='Other', max_length=32)),
                ('date', models.DateField()),
                ('note', models.TextField(blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={'ordering': ['-date', '-created_at']},
        ),
        migrations.AddIndex(
            model_name='expense',
            index=models.Index(fields=['date', 'category'], name='myapp_expen_date_15a6a7_idx'),
        ),
    ]
