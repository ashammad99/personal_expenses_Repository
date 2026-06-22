import re

from django.contrib.auth.hashers import make_password, check_password
from django.db import models

# Create your models here.
from django.db import models

from datetime import datetime, date, timedelta
from decimal import Decimal


class UserManager(models.Manager):
    """Custom manager for User model with validation"""

    def registration_validator(self, data):
        """Validate registration data"""
        errors = {}

        # First Name validation
        first_name = data.get('first_name', '').strip()
        if not first_name:
            errors['first_name'] = 'First name is required'
        elif len(first_name) < 2:
            errors['first_name'] = 'First name must be at least 2 characters'
        elif not first_name.isalpha():
            errors['first_name'] = 'First name should only contain letters'

        # Last Name validation
        last_name = data.get('last_name', '').strip()
        if not last_name:
            errors['last_name'] = 'Last name is required'
        elif len(last_name) < 2:
            errors['last_name'] = 'Last name must be at least 2 characters'
        elif not last_name.isalpha():
            errors['last_name'] = 'Last name should only contain letters'

        # Email validation
        email = data.get('email', '').strip().lower()
        if not email:
            errors['email'] = 'Email is required'
        elif not self.is_valid_email(email):
            errors['email'] = 'Please enter a valid email address'
        else:
            # Check if email already exists (NINJA BONUS)
            if User.objects.filter(email=email).exists():
                errors['email'] = 'An account with this email already exists'


        # Password validation
        password = data.get('password', '')
        if not password:
            errors['password'] = 'Password is required'
        elif len(password) < 8:
            errors['password'] = 'Password must be at least 8 characters'

        # Confirm password validation
        confirm_pw = data.get('confirm_pw', '')
        if not confirm_pw:
            errors['confirm_pw'] = 'Please confirm your password'
        elif password != confirm_pw:
            errors['confirm_pw'] = 'Passwords do not match'

        return errors

    def login_validator(self, data):
        """Validate login data"""
        errors = {}

        email = data.get('email', '').strip().lower()
        password = data.get('password', '')

        if not email:
            errors['email'] = 'Email is required'
        if not password:
            errors['password'] = 'Password is required'

        if not errors:
            # Try to get user
            try:
                user = User.objects.get(email=email)
                # Check password
                if not user.check_password(password):
                    errors['password'] = 'Invalid email or password'
            except User.DoesNotExist:
                errors['email'] = 'Invalid email or password'

        return errors

    @staticmethod
    def is_valid_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None


    def create_user(self, data):
        """Create user with validation"""
        errors = self.registration_validator(data)

        if errors:
            return {'success': False, 'errors': errors}

        # Create user
        user = self.create(
            first_name=data.get('first_name', '').strip(),
            last_name=data.get('last_name', '').strip(),
            email=data.get('email', '').strip().lower()
        )

        # Set password (hashed)
        user.set_password(data.get('password'))

        # Set birthday if provided
        if data.get('birthday'):
            user.birthday = data.get('birthday')

        user.save()

        return {'success': True, 'user': user}


class User(models.Model):
    """User model with authentication"""
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)  # Stores hashed password
    birthday = models.DateField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    def set_password(self, raw_password):
        """Hash and set password using Django's built-in method"""
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        """Check if password matches"""
        return check_password(raw_password, self.password)

    def get_full_name(self):
        """Return user's full name"""
        return f"{self.first_name} {self.last_name}"

    def get_age(self):
        """Get user's age"""
        if self.birthday:
            return UserManager.calculate_age(self.birthday)
        return None

    def get_total_expenses(self):
        """Get total expenses for user"""
        expenses = self.expenses_set.all()
        total = sum(exp.expense_amount for exp in expenses)
        return total

    def get_total_income(self):
        """Get total income for user"""
        incomes = self.income_set.all()
        total = sum(inc.income_amount for inc in incomes)
        return total

    def get_balance(self):
        """Get balance (income - expenses)"""
        return self.get_total_income() - self.get_total_expenses()

    class Meta:
        ordering = ['-created_at']
        db_table = 'users'


class CategoryManager(models.Manager):
    """Custom manager for Category model"""

    def validator(self, data):
        """Validate category data"""
        errors = {}

        # Category name validation
        cat_name = data.get('cat_name', '').strip()
        if not cat_name:
            errors['cat_name'] = 'Category name is required'
        elif len(cat_name) < 2:
            errors['cat_name'] = 'Category name must be at least 2 characters'
        elif len(cat_name) > 100:
            errors['cat_name'] = 'Category name must be less than 100 characters'

        # Description validation
        description = data.get('description', '').strip()
        if description and len(description) > 500:
            errors['description'] = 'Description must be less than 500 characters'

        # Check for duplicate category name for this user
        user = data.get('user')
        if user and cat_name:
            if Category.objects.filter(
                    user=user,
                    cat_name__iexact=cat_name
            ).exclude(pk=data.get('category_id')).exists():
                errors['cat_name'] = f'Category "{cat_name}" already exists'

        return errors

    def create_category(self, data):
        """Create category with validation"""
        errors = self.validator(data)

        if errors:
            return {'success': False, 'errors': errors}

        category = self.create(
            user=data.get('user'),
            cat_name=data.get('cat_name', '').strip(),
            description=data.get('description', '').strip()
        )

        return {'success': True, 'category': category}


class Category(models.Model):
    """Category model for expense categorization"""
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    cat_name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = CategoryManager()

    def __str__(self):
        return self.cat_name

    def get_expense_count(self):
        """Get number of expenses in this category"""
        return self.expenses_set.count()

    def get_category_total(self):
        """Get total amount spent in this category"""
        expenses = self.expenses_set.all()
        total = sum(exp.expense_amount for exp in expenses)
        return total

    def get_category_percentage(self):
        """Get percentage of total user spending"""
        user_total = self.user.get_total_expenses()
        if user_total == 0:
            return 0
        return (self.get_category_total() / user_total) * 100


class ExpenseManager(models.Manager):
    """Custom manager for Expense model"""

    def validator(self, data):
        """Validate expense data"""
        errors = {}

        # Amount validation
        try:
            amount = Decimal(str(data.get('expense_amount', 0)))
            if amount <= 0:
                errors['expense_amount'] = 'Amount must be greater than 0'
            elif amount > Decimal('999999.99'):
                errors['expense_amount'] = 'Amount is too large'
        except:
            errors['expense_amount'] = 'Please enter a valid amount'

        # Category validation
        category = data.get('category')
        if not category:
            errors['category'] = 'Category is required'
        elif category.user != data.get('user'):
            errors['category'] = 'Invalid category for this user'

        # Date validation
        expense_date = data.get('expense_date')
        if not expense_date:
            errors['expense_date'] = 'Date is required'
        else:
            try:
                if isinstance(expense_date, str):
                    exp_date = datetime.strptime(expense_date, '%Y-%m-%d').date()
                else:
                    exp_date = expense_date

                if exp_date > date.today():
                    errors['expense_date'] = 'Expense date cannot be in the future'
                elif exp_date < date.today() - timedelta(days=365 * 5):
                    errors['expense_date'] = 'Expense date is too old (more than 5 years)'
            except:
                errors['expense_date'] = 'Invalid date format (use YYYY-MM-DD)'

        # Note validation (optional)
        note = data.get('note', '').strip()
        if note and len(note) > 500:
            errors['note'] = 'Note must be less than 500 characters'

        return errors

    def create_expense(self, data):
        """Create expense with validation"""
        errors = self.validator(data)

        if errors:
            return {'success': False, 'errors': errors}

        expense = self.create(
            user=data.get('user'),
            category=data.get('category'),
            expense_amount=Decimal(str(data.get('expense_amount'))),
            note=data.get('note', '').strip(),
            expense_date=data.get('expense_date')
        )

        return {'success': True, 'expense': expense}

    def get_by_date_range(self, user, start_date, end_date):
        """Get expenses within date range"""
        return self.filter(
            user=user,
            expense_date__gte=start_date,
            expense_date__lte=end_date
        ).order_by('-expense_date')

    def get_monthly_expenses(self, user, year, month):
        """Get expenses for specific month"""
        return self.filter(
            user=user,
            expense_date__year=year,
            expense_date__month=month
        ).order_by('-expense_date')

    def get_this_month(self, user):
        """Get expenses for current month"""
        today = date.today()
        return self.get_monthly_expenses(user, today.year, today.month)


class Expense(models.Model):
    """Expense model for tracking expenses"""
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses_set')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='expenses_set')
    expense_amount = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.TextField(blank=True, null=True)
    expense_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ExpenseManager()

    def __str__(self):
        return f"{self.category.cat_name} - ${self.expense_amount} ({self.expense_date})"

class IncomeManager(models.Manager):
    """Custom manager for Income model"""

    def validator(self, data):
        """Validate income data"""
        errors = {}

        # Amount validation
        try:
            amount = Decimal(str(data.get('income_amount', 0)))
            if amount <= 0:
                errors['income_amount'] = 'Amount must be greater than 0'
            elif amount > Decimal('9999999.99'):
                errors['income_amount'] = 'Amount is too large'
        except:
            errors['income_amount'] = 'Please enter a valid amount'

        # Date validation
        income_date = data.get('income_date')
        if not income_date:
            errors['income_date'] = 'Date is required'
        else:
            try:
                if isinstance(income_date, str):
                    inc_date = datetime.strptime(income_date, '%Y-%m-%d').date()
                else:
                    inc_date = income_date

                if inc_date > date.today():
                    errors['income_date'] = 'Income date cannot be in the future'
            except:
                errors['income_date'] = 'Invalid date format (use YYYY-MM-DD)'

        return errors

    def create_income(self, data):
        """Create income with validation"""
        errors = self.validator(data)

        if errors:
            return {'success': False, 'errors': errors}

        income = self.create(
            user=data.get('user'),
            income_amount=Decimal(str(data.get('income_amount'))),
            income_date=data.get('income_date')
        )

        return {'success': True, 'income': income}

    def get_by_date_range(self, user, start_date, end_date):
        """Get income within date range"""
        return self.filter(
            user=user,
            income_date__gte=start_date,
            income_date__lte=end_date
        ).order_by('-income_date')

    def get_monthly_income(self, user, year, month):
        """Get income for specific month"""
        return self.filter(
            user=user,
            income_date__year=year,
            income_date__month=month
        ).order_by('-income_date')

    def get_this_month(self, user):
        """Get income for current month"""
        today = date.today()
        return self.get_monthly_income(user, today.year, today.month)


class Income(models.Model):
    """Income model for tracking income"""
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='income_set')
    income_amount = models.DecimalField(max_digits=12, decimal_places=2)
    income_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = IncomeManager()

    def __str__(self):
        return f"Income - ${self.income_amount} ({self.income_date})"
