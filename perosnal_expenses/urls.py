from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('check_email/', views.check_email_ajax, name='check_email'),
    path('about/', views.about_view, name='about'),
    path('profile', views.profile, name='profile'),

    # Dashboard
    path('dashboard', views.dashboard, name='dashboard'),

    # Expenses
    path('expenses/', views.expense_list, name='expense_list'),
    path('expenses/create/', views.create_expense, name='create_expense'),
    path('expenses/<int:pk>/edit/', views.edit_expense, name='edit_expense'),
    path('expenses/<int:pk>/delete/', views.delete_expense, name='delete_expense'),

    # Categories
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.create_category, name='create_category'),
    path('categories/<int:pk>/edit/', views.edit_category, name='edit_category'),
    path('categories/<int:pk>/delete/', views.delete_category, name='delete_category'),

    # Incomes
    path('incomes/', views.income_list, name='income_list'),
    path('incomes/create/', views.create_income, name='create_income'),
    path('incomes/show/', views.income_show, name='income_show'),
    path('incomes/store/', views.income_store, name='income_store'),
    path('incomes/<int:pk>/expenses/', views.income_expenses, name='income_expenses'),
    path('incomes/<int:pk>/delete/', views.delete_income, name='delete_income'),

    # Statistics
    path('statistics/daily-average/', views.daily_average, name='daily_average'),
    path('statistics/category-totals/', views.category_totals, name='category_totals'),
    path('statistics/daily/', views.daily, name='daily'),

    path('ai-advisor/', views.ai_advisor, name='ai_advisor'),

]
