# ?? Personal Expenses Managment System

A full-stack personal finance management web application built with **Django** and **Bootstrap 5**. Track your income, manage expenses by category, and get AI-powered financial advice using Google Gemini.

---

## ?? Live Demo

> Deployed on AWS EC2  
> **URL:** `http://your-aws-url.amazonaws.com`

---

## ?? Screenshots

| Dashboard | Expenses | AI Advisor |
|-----------|----------|------------|
| ![dashboard](screenshots/dashboard.png) | ![expenses](screenshots/expenses.png) | ![ai](screenshots/ai_advisor.png) |

---

## ? Features

- ?? **User Authentication** — Register & Login with session-based auth
- ?? **Dashboard** — Monthly overview with income, expenses, remaining balance, and pie chart
- ?? **Expense Management** — Create, edit, delete expenses with category tagging
- ?? **Income Management** — Track multiple income sources by month
- ??? **Category Management** — Custom categories with spending breakdown
- ?? **Statistics & Charts** — Daily average, category totals, daily expense chart
- ?? **AI Financial Advisor** — Get personalized financial advice powered by Google Gemini 2.5 Flash
- ?? **AJAX** — Real-time email availability check on registration
- ?? **Responsive Design** — Works on mobile, tablet, and desktop

---

## ??? Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 6.0 |
| Frontend | Bootstrap 5, Bootstrap Icons |
| Database | MySQL |
| Charts | Chart.js |
| AI | Google Gemini 2.5 Flash API |
| Deployment | AWS EC2 |
| Auth | Session-based (custom User model) |

---

## ?? Project Structure

```
personal_expenses_project/
¦
+-- personal_expenses/            # Main Django app
¦   +-- templates/
¦   ¦   +-- base.html             # Master layout with sidebar
¦   ¦   +-- login_register.html   # Login & Registration
¦   ¦   +-- dashboard.html        # Main dashboard
¦   ¦   +-- expense_list.html     # Expenses list
¦   ¦   +-- edit_expense.html     # Edit expense
¦   ¦   +-- create_expense.html   # Create expense
¦   ¦   +-- category_list.html    # Categories list
¦   ¦   +-- create_category.html  # Create category
¦   ¦   +-- edit_category.html    # Edit category
¦   ¦   +-- income_list.html      # Income list
¦   ¦   +-- income_create.html    # Create income
¦   ¦   +-- income_expenses.html  # Expenses by income month
¦   ¦   +-- ai_advisor.html       # AI Financial Advisor
¦   ¦   +-- statistics/
¦   ¦       +-- daily_average.html
¦   ¦       +-- category_totals.html
¦   ¦       +-- daily_chart.html
¦   ¦
¦   +-- models.py                 # User, Expense, Income, Category
¦   +-- views.py                  # All view functions
¦   +-- urls.py                   # URL routing
¦   +-- admin.py
¦
+-- manage.py
+-- requirements.txt
+-- README.md
```

---

## ?? Setup & Installation

### Prerequisites
- Python 3.10+
- MySQL Server
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/personal-expenses.git
cd personal-expenses
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL Database

Create a MySQL database:
```sql
CREATE DATABASE expenses_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Update `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE':   'django.db.backends.mysql',
        'NAME':     'expenses_db',
        'USER':     'root',
        'PASSWORD': 'your_mysql_password',
        'HOST':     'localhost',
        'PORT':     '3306',
    }
}
```

### 5. Configure Environment Variables

Add to `settings.py`:
```python
SECRET_KEY      = 'your-django-secret-key'
GEMINI_API_KEY  = 'your-gemini-api-key'
DEBUG           = False   # Set True for development
ALLOWED_HOSTS   = ['your-domain.com', 'localhost']
```

### 6. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Run Development Server

```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## ?? Requirements

Create `requirements.txt`:

```txt
Django>=6.0
mysqlclient
```

Generate from your environment:
```bash
pip freeze > requirements.txt
```

---

## ??? URL Routes

| URL | View | Description |
|-----|------|-------------|
| `/` | `dashboard` | Main dashboard |
| `/login/` | `login_view` | Login page |
| `/register/` | `register_view` | Registration page |
| `/logout/` | `logout_view` | Logout |
| `/expenses/` | `expense_list` | All expenses |
| `/expenses/create/` | `create_expense` | Add expense |
| `/expenses/<pk>/edit/` | `edit_expense` | Edit expense |
| `/expenses/<pk>/delete/` | `delete_expense` | Delete expense |
| `/categories/` | `category_list` | All categories |
| `/categories/create/` | `create_category` | Add category |
| `/categories/<pk>/edit/` | `edit_category` | Edit category |
| `/categories/<pk>/delete/` | `delete_category` | Delete category |
| `/incomes/` | `income_list` | All income entries |
| `/incomes/create/` | `create_income` | Add income |
| `/incomes/<pk>/expenses/` | `income_expenses` | Expenses for income month |
| `/statistics/daily-average/` | `daily_average` | Daily average report |
| `/statistics/category-totals/` | `category_totals` | Totals by category |
| `/statistics/daily/` | `daily` | Daily chart |
| `/ai-advisor/` | `ai_advisor` | AI financial advice |
| `/api/summary/` | `api_expense_summary` | JSON API endpoint |
| `/api/check-email/` | `check_email` | AJAX email check |

---

## ??? Database Models

### User
| Field | Type | Notes |
|---|---|---|
| `first_name` | CharField | Required |
| `last_name` | CharField | Required |
| `email` | EmailField | Unique |
| `password` | CharField | Hashed (bcrypt) |
| `created_at` | DateTimeField | Auto |

### Expense
| Field | Type | Notes |
|---|---|---|
| `user` | ForeignKey ? User | Owner |
| `category` | ForeignKey ? Category | Nullable |
| `expense_amount` | DecimalField | > 0 |
| `note` | TextField | Optional |
| `expense_date` | DateField | Required |

### Income
| Field | Type | Notes |
|---|---|---|
| `user` | ForeignKey ? User | Owner |
| `income_amount` | DecimalField | > 0 |
| `income_date` | DateField | Required |

### Category
| Field | Type | Notes |
|---|---|---|
| `user` | ForeignKey ? User | Owner |
| `cat_name` | CharField | Unique per user |
| `description` | TextField | Optional |

---

## ?? Security

- ? **CSRF Protection** — `{% csrf_token %}` on all POST forms
- ? **Session Authentication** — No unauthenticated access to any page
- ? **User Data Isolation** — All queries filtered by `user=request.user`
- ? **Password Hashing** — Django's bcrypt hasher
- ? **SQL Injection Prevention** — Django ORM (no raw SQL)
- ? **API Key Protection** — Stored in `settings.py`, not in source code

---

## ?? AI Financial Advisor

Powered by **Google Gemini 2.5 Flash**.

Sends the user's monthly financial data to Gemini and receives personalized recommendations:

```
Input  ? Monthly income, total expenses, spending by category
Output ? Financial health assessment + actionable tips + savings goal
```

Get your free API key at: [aistudio.google.com](https://aistudio.google.com)

---

## ?? API Endpoint

```
GET /api/summary/
```

Returns current month financial summary as JSON:

```json
{
    "month":          "June 2026",
    "total_income":   3000.00,
    "total_expenses": 1800.00,
    "remaining":      1200.00,
    "spent_percent":  60
}
```

---

## ?? AWS Deployment

### EC2 Setup

```bash
# 1. SSH into your EC2 instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# 2. Install dependencies
sudo apt update
sudo apt install python3-pip python3-venv mysql-server nginx

# 3. Clone project
git clone https://github.com/yourusername/personal-expenses.git
cd personal-expenses

# 4. Setup virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 5. Configure settings
nano personal_expenses_project/settings.py
# Set DEBUG=False, ALLOWED_HOSTS, DB credentials, GEMINI_API_KEY

# 6. Migrate
python manage.py migrate
python manage.py collectstatic

# 7. Run with gunicorn
pip install gunicorn
gunicorn personal_expenses_project.wsgi:application --bind 0.0.0.0:8000
```

---

## ?? Author

**Ahmed Hammad**  
GitHub: [@ashammad99](https://github.com/ashammad99)

---

## ?? License

This project is for educational purposes as part of a solo project assignment.