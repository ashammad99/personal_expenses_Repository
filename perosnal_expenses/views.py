import os
from datetime import date, timedelta, datetime
from decimal import Decimal
import urllib.request
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib import messages
import json

from .models import User, Income, Expense, Category


def index(request):
    """Display login/registration page"""
    if 'user_id' in request.session:
        return redirect('dashboard')
    return render(request, 'login_reg.html')


def register(request):
    """Handle user registration"""
    if request.method == 'POST':
        data = {
            'first_name': request.POST.get('first_name', ''),
            'last_name': request.POST.get('last_name', ''),
            'email': request.POST.get('email', ''),
            'password': request.POST.get('password', ''),
            'confirm_pw': request.POST.get('confirm_pw', ''),
        }

        result = User.objects.create_user(data)

        if result['success']:
            user = result['user']
            request.session['user_id'] = user.id
            request.session['user_name'] = user.get_full_name()
            messages.success(request, f'Successfully registered!')
            return redirect('dashboard')
        else:
            for field, error in result['errors'].items():
                messages.error(request, error)
            return render(request, 'login_reg.html', {
                'old_data': data,
                'errors': result['errors']
            })

    return redirect('index')

def get_session_user(request):
    """Get current logged-in user from session"""
    user_id = request.session.get('user_id')
    if not user_id:
        return None
    try:
        return User.objects.get(id=user_id)
    except User.DoesNotExist:
        return None

def login(request):
    """Handle user login"""
    if request.method == 'POST':
        data = {
            'email': request.POST.get('email', ''),
            'password': request.POST.get('password', '')
        }

        errors = User.objects.login_validator(data)

        if errors:
            for field, error in errors.items():
                messages.error(request, error)
            return render(request, 'login_reg.html', {
                'login_errors': errors,
                'login_data': data
            })

        user = User.objects.get(email=data['email'])
        request.session['user_id'] = user.id
        request.session['user_name'] = user.get_full_name()
        messages.success(request, f'Successfully logged in!')
        return redirect('dashboard')

    return redirect('index')


def dashboard(request):
    user = get_session_user(request)

    filter_type = request.GET.get('filter', 'month')
    today = date.today()

    if filter_type == 'month':
        start_date = date(today.year, today.month, 1)
        end_date = today
    elif filter_type == 'quarter':
        quarter = (today.month - 1) // 3 + 1
        start_date = date(today.year, (quarter - 1) * 3 + 1, 1)
        end_date = today
    elif filter_type == 'year':
        start_date = date(today.year, 1, 1)
        end_date = date(today.year, 12, 31)
    else:
        start_date = None
        end_date = today

    if start_date:
        expenses = user.expenses_set.filter(expense_date__gte=start_date, expense_date__lte=end_date)
        income = user.income_set.filter(income_date__gte=start_date, income_date__lte=end_date)
    else:
        expenses = user.expenses_set.all()
        income = user.income_set.all()

    total_income = sum(i.income_amount for i in income) if income else 0
    total_expenses = sum(e.expense_amount for e in expenses) if expenses else 0
    balance = total_income - total_expenses

    category_data = []
    for cat in user.categories.all():
        cat_expenses = expenses.filter(category=cat)
        cat_total = sum(e.expense_amount for e in cat_expenses)
        if cat_total > 0:
            category_data.append({
                'name': cat.cat_name,
                'total': float(cat_total),
                'count': cat_expenses.count(),
                'percentage': round(cat_total / total_expenses * 100, 1) if total_expenses > 0 else 0,
            })
    category_data.sort(key=lambda x: x['total'], reverse=True)

    # Chart data — match Laravel: $chartLabels, $chartData
    chart_labels = json.dumps([c['name'] for c in category_data])
    chart_data = json.dumps([c['total'] for c in category_data])

    # Spent percentage — match Laravel: round($expenses / $income * 100)
    spent_percent = round(total_expenses / total_income * 100) if total_income > 0 else 0

    context = {
        # Summary cards — match Laravel: $income, $expenses
        'income': float(total_income),
        'expenses': float(total_expenses),
        'remaining': float(balance),
        'spent_percent': spent_percent,

        # Chart — match Laravel: $chartLabels, $chartData
        'chart_labels': chart_labels,
        'chart_data': chart_data,

        # Table — match Laravel: $recentExpenses
        'recent_expenses': expenses.select_related('category').order_by('-expense_date')[:10],

        # Extra
        'category_data': category_data,
        'filter_type': filter_type,
        'user_name': request.session.get('user_name', ''),
    }
    return render(request, 'dashboard.html', context)


def logout(request):
    """Handle user logout"""
    request.session.flush()
    messages.success(request, 'Successfully logged out!')
    return redirect('index')

def about_view(request):
    return render(request, 'about.html')

def check_email_ajax(request):
    """Check if email is unique via AJAX"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            email = data.get('email', '').strip().lower()

            if not email:
                return JsonResponse({'available': False, 'message': 'Email is required'})

            if User.objects.filter(email=email).exists():
                return JsonResponse({'available': False, 'message': 'Email already in use'})
            else:
                return JsonResponse({'available': True, 'message': 'Email is available'})
        except:
            return JsonResponse({'error': 'Invalid request'})

    return JsonResponse({'error': 'Method not allowed'})


def income_list(request):
    user = get_session_user(request)
    income = user.income_set.all().order_by('-income_date')

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    if start_date:
        income = income.filter(income_date__gte=start_date)
    if end_date:
        income = income.filter(income_date__lte=end_date)

    income_qs = list(income)
    total_income = sum(i.income_amount for i in income_qs)
    avg_income = total_income / len(income_qs) if income_qs else 0

    return render(request, 'incomes/income_list.html', {
        'income_records': income_qs,
        'total_income': total_income,
        'avg_income': avg_income,
        'start_date': start_date,
        'end_date': end_date,
    })


def income_show(request, pk):
    """
    Laravel: show($id) — Show a single income
    Route: incomes.show
    """
    user = get_session_user(request)
    income = get_object_or_404(Income, pk=pk, user=user)

    context = {
        'income': income,
    }
    return render(request, 'incomes/income_show.html', context)



def create_income(request):
    """
    Laravel: create() — Show create form
    Route: incomes.create
    """
    return render(request, 'incomes/income_create.html')



def income_store(request):
    """
    Laravel: store(Request $request) — Handle create form POST
    Route: incomes.store
    """
    if request.method != 'POST':
        return redirect('create_income')

    user = get_session_user(request)
    errors = {}
    form_data = {
        'income_amount': request.POST.get('income_amount', '').strip(),
        'income_date': request.POST.get('income_date', '').strip(),
    }

    # Validate income_amount
    if not form_data['income_amount']:
        errors['income_amount'] = 'Income amount is required'
    else:
        try:
            amount = Decimal(form_data['income_amount'])
            if amount < 0:
                errors['income_amount'] = 'Income amount must be at least 0'
        except:
            errors['income_amount'] = 'Income amount must be a valid number'

    # Validate income_date
    income_date = None
    if not form_data['income_date']:
        errors['income_date'] = 'Date is required'
    else:
        try:
            income_date = datetime.strptime(form_data['income_date'], '%Y-%m-%d').date()
        except:
            errors['income_date'] = 'Please enter a valid date'

    if errors:
        return render(request, 'incomes/income_create.html', {
            'errors': errors,
            'form_data': form_data,
        })

    Income.objects.create(
        user=user,
        income_amount=Decimal(form_data['income_amount']),
        income_date=income_date,
    )

    messages.success(request, 'Income created successfully!')
    return redirect('income_list')

def income_expenses(request, pk):
    """
    Laravel: expenses($id) — Show expenses for a given income month
    Route: incomes.expenses
    """
    user = get_session_user(request)
    income = get_object_or_404(Income, pk=pk, user=user)

    expenses = Expense.objects.filter(
        user=user,
        expense_date__year=income.income_date.year,
        expense_date__month=income.income_date.month,
    ).select_related('category').order_by('-expense_date')

    total_expenses = sum(exp.expense_amount for exp in expenses)
    remaining = income.income_amount - total_expenses

    context = {
        'income': income,
        'expenses': expenses,
        'total_expenses': total_expenses,
        'remaining': remaining,
    }
    return render(request, 'incomes/income_expenses.html', context)


def delete_income(request, pk):
    user   = get_session_user(request)
    income = get_object_or_404(Income, pk=pk, user=user)

    if request.method == 'POST':
        income.delete()
        messages.success(request, 'Income deleted successfully!')
        return redirect('income_list')

    return redirect('income_list')
def create_expense(request):
    user = get_session_user(request)
    categories = user.categories.all()
    errors = {}

    if request.method == 'POST':
        try:
            expense_amount = Decimal(request.POST.get('expense_amount', '0'))
        except:
            expense_amount = 0

        category_id = request.POST.get('category')
        expense_date_str = request.POST.get('expense_date', '')
        note = request.POST.get('note', '').strip()

        try:
            expense_date = datetime.strptime(expense_date_str, '%Y-%m-%d').date()
        except:
            expense_date = None

        try:
            category = Category.objects.get(id=category_id, user=user)
        except:
            category = None

        errors = Expense.objects.validator({
            'user': user, 'category': category,
            'expense_amount': expense_amount, 'expense_date': expense_date, 'note': note,
        })

        if not errors:
            Expense.objects.create(
                user=user, category=category,
                expense_amount=expense_amount, note=note, expense_date=expense_date,
            )
            messages.success(request, f'Expense of ${expense_amount} recorded successfully!')
            return redirect('dashboard')

    return render(request, 'expenses/create_expense.html', {'errors': errors, 'categories': categories})


def expense_list(request):
    user = get_session_user(request)
    expenses = user.expenses_set.all().order_by('-expense_date')

    category_id = request.GET.get('category')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if category_id:
        expenses = expenses.filter(category_id=category_id)
    if start_date:
        expenses = expenses.filter(expense_date__gte=start_date)
    if end_date:
        expenses = expenses.filter(expense_date__lte=end_date)

    return render(request, 'expenses/expense_list.html', {
        'expenses': expenses,
        'categories': user.categories.all(),
        'selected_category': category_id,
        'start_date': start_date,
        'end_date': end_date,
    })


def edit_expense(request, pk):
    user = get_session_user(request)
    expense = get_object_or_404(Expense, pk=pk, user=user)
    categories = user.categories.all()
    errors = {}

    if request.method == 'POST':
        try:
            expense_amount = Decimal(request.POST.get('expense_amount', '0'))
        except:
            expense_amount = 0

        category_id = request.POST.get('category')
        expense_date_str = request.POST.get('expense_date', '')
        note = request.POST.get('note', '').strip()

        try:
            expense_date = datetime.strptime(expense_date_str, '%Y-%m-%d').date()
        except:
            expense_date = None

        try:
            category = Category.objects.get(id=category_id, user=user)
        except:
            category = None

        errors = Expense.objects.validator({
            'user': user, 'category': category,
            'expense_amount': expense_amount, 'expense_date': expense_date, 'note': note,
        })

        if not errors:
            expense.expense_amount = expense_amount
            expense.category = category
            expense.expense_date = expense_date
            expense.note = note
            expense.save()
            messages.success(request, 'Expense updated successfully!')
            return redirect('expense_list')

    return render(request, 'expenses/edit_expense.html', {'expense': expense, 'categories': categories, 'errors': errors})


def delete_expense(request, pk):
    user = get_session_user(request)
    expense = get_object_or_404(Expense, pk=pk, user=user)

    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Expense deleted successfully!')
        return redirect('expense_list')

    return render(request, 'confirm_delete_expense.html', {'expense': expense})

def category_list(request):
    user = get_session_user(request)
    categories = user.categories.all().order_by('-created_at')
    return render(request, 'categories/category_list.html', {'categories': categories})


def create_category(request):
    user = get_session_user(request)
    errors = {}

    if request.method == 'POST':
        cat_name = request.POST.get('cat_name', '').strip()
        description = request.POST.get('description', '').strip()

        errors = Category.objects.validator({'cat_name': cat_name, 'description': description, 'user': user})

        if not errors:
            Category.objects.create(user=user, cat_name=cat_name, description=description)
            messages.success(request, f'Category "{cat_name}" created successfully!')
            return redirect('dashboard')

    return render(request, 'categories/create_category.html', {'errors': errors})


def edit_category(request, pk):
    user = get_session_user(request)
    category = get_object_or_404(Category, pk=pk, user=user)
    errors = {}

    if request.method == 'POST':
        cat_name = request.POST.get('cat_name', '').strip()
        description = request.POST.get('description', '').strip()

        errors = Category.objects.validator(
            {'cat_name': cat_name, 'description': description, 'user': user, 'category_id': pk})

        if not errors:
            category.cat_name = cat_name
            category.description = description
            category.save()
            messages.success(request, 'Category updated successfully!')
            return redirect('category_list')

    return render(request, 'categories/edit_category.html', {'category': category, 'errors': errors})


def delete_category(request, pk):
    user = get_session_user(request)
    category = get_object_or_404(Category, pk=pk, user=user)

    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Category deleted successfully!')
        return redirect('category_list')

    return render(request, 'confirm_delete_category.html', {'category': category})


def profile(request):
    pass


def daily_average(request):
    """
    Laravel: StatisticsController@dailyAverage
    Shows average daily expense and per-day totals for current month.
    Context: $average → average | $dailyTotals → daily_totals
    """
    user = get_session_user(request)
    today = date.today()

    # Get all expenses for current month
    expenses = Expense.objects.filter(
        user=user,
        expense_date__year=today.year,
        expense_date__month=today.month,
    ).order_by('expense_date')

    # Build daily totals dict {date: total}
    # Laravel: $dailyTotals as $date => $amount
    daily_totals = {}
    for expense in expenses:
        d = expense.expense_date
        daily_totals[d] = daily_totals.get(d, 0) + expense.expense_amount

    # Calculate average
    # Laravel: $average
    total = sum(daily_totals.values())
    average = total / len(daily_totals) if daily_totals else 0

    return render(request, 'statistics/daily_average.html', {
        'daily_totals': daily_totals,
        'average': average,
        'today': today,
    })


def category_totals(request):
    """
    Laravel: StatisticsController@categoryTotals
    Shows total spending per category for current month.
    Context: $data → data (list of dicts with category, total, percentage)
    """
    user = get_session_user(request)
    today = date.today()

    expenses = Expense.objects.filter(
        user=user,
        expense_date__year=today.year,
        expense_date__month=today.month,
    ).select_related('category')

    # Group by category
    # Laravel: $data[]['category'], $data[]['total']
    totals = {}
    for expense in expenses:
        cat_name = expense.category.cat_name if expense.category else '—'
        totals[cat_name] = totals.get(cat_name, 0) + expense.expense_amount

    grand_total = sum(totals.values())

    # Build data list with percentage (added vs Laravel)
    data = [
        {
            'category': cat,
            'total': total,
            'percentage': round(total / grand_total * 100, 1) if grand_total > 0 else 0,
        }
        for cat, total in sorted(totals.items(), key=lambda x: x[1], reverse=True)
    ]

    return render(request, 'statistics/category_totals.html', {
        'data': data,
        'grand_total': grand_total,
        'today': today,
    })



def daily(request):
    """
    Laravel: StatisticsController@daily
    Bar chart of daily expenses for current month.
    Context: $chartData['labels'] → chart_labels | $chartData['data'] → chart_data
    """
    user = get_session_user(request)
    today = date.today()

    expenses = Expense.objects.filter(
        user=user,
        expense_date__year=today.year,
        expense_date__month=today.month,
    ).order_by('expense_date')

    # Build chart data
    # Laravel: $chartData['labels'], $chartData['data']
    daily_totals = {}
    for expense in expenses:
        d = expense.expense_date.strftime('%d %b')
        daily_totals[d] = daily_totals.get(d, 0) + float(expense.expense_amount)

    chart_labels = json.dumps(list(daily_totals.keys()))
    chart_data = json.dumps(list(daily_totals.values()))

    return render(request, 'statistics/daily_chart.html', {
        'chart_labels': chart_labels,
        'chart_data': chart_data,
        'today': today,
    })


def ai_advisor(request):
    """
    GET  → show the advisor page
    POST → send income/expenses to Claude API → get financial recommendation
    """
    user = get_session_user(request)
    today = date.today()
    advice = None
    error = None

    # Pre-load current month data for the form
    expenses = user.expenses_set.filter(
        expense_date__year=today.year,
        expense_date__month=today.month,
    ).select_related('category')

    incomes = user.income_set.filter(
        income_date__year=today.year,
        income_date__month=today.month,
    )

    total_income = float(sum(i.income_amount for i in incomes))
    total_expenses = float(sum(e.expense_amount for e in expenses))
    remaining = total_income - total_expenses

    # Category breakdown
    category_breakdown = {}
    for expense in expenses:
        cat = expense.category.cat_name if expense.category else 'Uncategorized'
        category_breakdown[cat] = category_breakdown.get(cat, 0) + float(expense.expense_amount)

    if request.method == 'POST':
        try:
            # Build the prompt
            breakdown_text = '\n'.join(
                f"  - {cat}: ${amount:.2f}"
                for cat, amount in sorted(category_breakdown.items(), key=lambda x: x[1], reverse=True)
            ) or '  - No expenses recorded'

            prompt = f"""You are a personal financial advisor. Analyze this user's financial data for {today.strftime('%B %Y')} and give practical, friendly advice in 3-5 bullet points.

Financial Summary:
- Monthly Income:   ${total_income:.2f}
- Total Expenses:   ${total_expenses:.2f}
- Remaining:        ${remaining:.2f}
- Spent:            {round(total_expenses / total_income * 100) if total_income > 0 else 0}% of income

Spending by Category:
{breakdown_text}

Please provide:
1. A brief assessment of their financial health
2. 2-3 specific actionable tips based on their spending pattern
3. A savings goal recommendation

Keep it concise, friendly, and practical. Use simple language."""

            # Call Google Gemini 2.5 Flash API
            GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
            api_url = (
                f'https://generativelanguage.googleapis.com/v1beta/models/'
                f'gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}'
            )

            payload = json.dumps({
                'contents': [
                    {
                        'parts': [
                            {'text': prompt}
                        ]
                    }
                ],
                'generationConfig': {
                    'maxOutputTokens': 1024,
                    'temperature': 0.7,
                }
            }).encode('utf-8')

            req = urllib.request.Request(
                api_url,
                data=payload,
                headers={'Content-Type': 'application/json'},
                method='POST'
            )

            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                # Gemini response structure:
                # result['candidates'][0]['content']['parts'][0]['text']
                advice = result['candidates'][0]['content']['parts'][0]['text']

        except Exception as e:
            error = f'Could not get advice at this time. Please try again. ({str(e)})'

    return render(request, 'ai_advisor.html', {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'remaining': remaining,
        'category_breakdown': category_breakdown,
        'month': today.strftime('%B %Y'),
        'advice': advice,
        'error': error,
    })