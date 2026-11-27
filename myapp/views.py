from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from django.utils import timezone

from .forms import ExpenseForm
from .models import Expense


def dashboard(request):
    today = timezone.localdate()
    filter_errors = []
    month_value = request.GET.get('month', today.strftime('%Y-%m'))
    try:
        month_start = date.fromisoformat(f'{month_value}-01')
    except ValueError:
        month_start = today.replace(day=1)
        month_value = month_start.strftime('%Y-%m')
        filter_errors.append('Choose a valid month.')
    if month_start.month == 12:
        next_month = date(month_start.year + 1, 1, 1)
    else:
        next_month = date(month_start.year, month_start.month + 1, 1)

    month_expenses = Expense.objects.filter(last_action__in=[Expense.LastAction.ADDED, Expense.LastAction.EDITED], date__gte=month_start, date__lt=next_month)
    monthly_total = month_expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
    monthly_count = month_expenses.count()
    top_category = month_expenses.values('category').annotate(total=Sum('amount')).order_by('-total').first()

    expenses = Expense.objects.filter(last_action__in=[Expense.LastAction.ADDED, Expense.LastAction.EDITED])
    category = request.GET.get('category', '')
    search_input = request.GET.get('q', '').strip()
    if len(search_input) > 120:
        filter_errors.append('Title search is limited to 120 characters.')
    search = search_input[:120]
    date_from_value = request.GET.get('date_from', '').strip()
    date_to_value = request.GET.get('date_to', '').strip()
    date_from = parse_date(date_from_value) if date_from_value else None
    date_to = parse_date(date_to_value) if date_to_value else None
    if date_from_value and not date_from:
        filter_errors.append('Enter a valid start date.')
        date_from_value = ''
    if date_to_value and not date_to:
        filter_errors.append('Enter a valid end date.')
        date_to_value = ''
    if date_from and date_from > today:
        filter_errors.append('Start date cannot be in the future.')
    if date_to and date_to > today:
        filter_errors.append('End date cannot be in the future.')
    date_range_valid = not any('date' in error.lower() for error in filter_errors)
    if date_from and date_to and date_from > date_to:
        filter_errors.append('Start date must be on or before end date.')
        date_range_valid = False
    if not date_from:
        date_from_value = ''
    if not date_to:
        date_to_value = ''
    sort = request.GET.get('sort', 'date')
    if category in Expense.Category.values:
        expenses = expenses.filter(category=category)
    else:
        category = ''
    if date_range_valid and date_from:
        expenses = expenses.filter(date__gte=date_from)
    if date_range_valid and date_to:
        expenses = expenses.filter(date__lte=date_to)
    if search:
        expenses = expenses.filter(title__icontains=search)
    sort_fields = {'date': '-date', 'oldest': 'date', 'amount': '-amount', 'amount_low': 'amount', 'title': 'title'}
    if sort not in sort_fields:
        sort = 'date'
    page_obj = Paginator(expenses.order_by(sort_fields[sort], '-created_at'), 8).get_page(request.GET.get('page'))
    query_params = request.GET.copy()
    query_params.pop('page', None)
    query_params['q'] = search
    if date_from_value:
        query_params['date_from'] = date_from_value
    else:
        query_params.pop('date_from', None)
    if date_to_value:
        query_params['date_to'] = date_to_value
    else:
        query_params.pop('date_to', None)

    context = {
        'today': today, 'month_value': month_value, 'monthly_total': monthly_total,
        'month_start': month_start, 'monthly_count': monthly_count, 'top_category': top_category,
        'categories': Expense.Category.choices,
        'expenses': page_obj, 'page_obj': page_obj, 'category': category,
        'search': search, 'date_from': date_from_value, 'date_to': date_to_value,
        'filter_error': ' '.join(filter_errors),
        'sort': sort, 'query_string': query_params.urlencode(),
    }
    if request.headers.get('HX-Request') == 'true' and request.headers.get('HX-Target') == 'expense-results':
        context['hx_partial'] = True
        return render(request, 'myapp/partials/dashboard_update.html', context)
    return render(request, 'myapp/dashboard.html', context)


def expense_create(request):
    form = ExpenseForm(request.POST if request.method == 'POST' else None, initial={'date': timezone.localdate()})
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Expense added successfully.')
        return redirect('dashboard')
    return render(request, 'myapp/expense_form.html', {'form': form, 'is_edit': False})


def expense_edit(request, pk):
    expense = get_object_or_404(Expense, pk=pk, last_action__in=[Expense.LastAction.ADDED, Expense.LastAction.EDITED])
    form = ExpenseForm(request.POST if request.method == 'POST' else None, instance=expense)
    if request.method == 'POST' and form.is_valid():
        expense = form.save(commit=False)
        expense.last_action = Expense.LastAction.EDITED
        expense.save()
        messages.success(request, 'Expense updated successfully.')
        return redirect('dashboard')
    return render(request, 'myapp/expense_form.html', {'form': form, 'is_edit': True, 'expense': expense})


def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk, last_action__in=[Expense.LastAction.ADDED, Expense.LastAction.EDITED])
    if request.method == 'POST':
        expense.last_action = Expense.LastAction.DELETED
        expense.save(update_fields=['last_action', 'updated_at'])
        messages.success(request, 'Expense moved to history.')
        return redirect('dashboard')
    return render(request, 'myapp/expense_confirm_delete.html', {'expense': expense})


def history(request):
    entries = Expense.objects.all()
    action = request.GET.get('action', '')
    if action in Expense.LastAction.values:
        entries = entries.filter(last_action=action)
    page_obj = Paginator(entries.order_by('-updated_at', '-pk'), 15).get_page(request.GET.get('page'))
    return render(request, 'myapp/history.html', {
        'entries': page_obj,
        'page_obj': page_obj,
        'action': action,
        'deleted_count': Expense.objects.filter(last_action=Expense.LastAction.DELETED).count(),
        'actions': Expense.LastAction.choices,
    })


def clear_deleted(request):
    if request.method == 'POST':
        deleted_count, _ = Expense.objects.filter(last_action=Expense.LastAction.DELETED).delete()
        messages.success(request, f'{deleted_count} deleted expense record(s) cleared.')
    return redirect('history')
