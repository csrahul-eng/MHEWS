# 📖 The Django Handbook: Learning Web Development Through MoodMate

Welcome! If you are a student learning Python and web development, this book is written specifically for you.

Instead of teaching Django using boring, isolated theory, this guide uses **MoodMate**—the actual codebase sitting right in this folder—to show you how a complete, real-world web application works from the inside out.

---

## 📑 Table of Contents
1. [Chapter 1: The Big Picture (How the Web & Django Work)](#chapter-1-the-big-picture)
2. [Chapter 2: Project Anatomy (Why So Many Files?)](#chapter-2-project-anatomy)
3. [Chapter 3: The Brain of Django — `settings.py` & URLs](#chapter-3-the-brain-of-django)
4. [Chapter 4: The 'M' in MTV — Models and the Database](#chapter-4-models-and-the-database)
5. [Chapter 5: Pure Python Logic — Rotation & Scoring Engine](#chapter-5-pure-python-logic)
6. [Chapter 6: The 'V' in MTV — Views (The Decision Makers)](#chapter-6-views-the-decision-makers)
7. [Chapter 7: Security & Access — Decorators and Roles](#chapter-7-security--access)
8. [Chapter 8: The 'T' in MTV — Templates and UI](#chapter-8-templates-and-ui)
9. [Chapter 9: The Journey of a Click (Tracing a Request)](#chapter-9-the-journey-of-a-click)
10. [Chapter 10: Django Student Cheatsheet](#chapter-10-django-student-cheatsheet)

---

## Chapter 1: The Big Picture

### What actually happens when you visit a website?
When you open Chrome or Safari and type `http://127.0.0.1:8000/login/`:
1. Your browser sends an **HTTP Request** over the network saying: *"Hey server, get me the page at `/login/`"*.
2. The server receives that text message, processes it, and sends back an **HTTP Response** (usually HTML, CSS, or JSON).
3. Your browser draws the HTML on your screen.

### Django's Architectural Pattern: MTV
In classical software engineering, you often hear of **MVC** (Model-View-Controller). Django uses a slightly modified pattern called **MTV**:

```
 [ Browser ]
      │ (1. HTTP Request)
      ▼
 [ urls.py ] ────────► Routes the path to the correct View
      │
      ▼
 [ views.py ] ───────► (The Brain / Controller)
   ▲        ▲
   │        │ Queries / Saves
   │        ▼
   │   [ models.py ] ──► (The Database / Model)
   │
   │ Renders data into HTML
   ▼
 [ templates/*.html ] ─► (The Presentation / Template)
      │
      ▼ (2. HTTP Response: HTML + CSS)
 [ Browser ]
```

- **M (Model)**: Defines what your database tables look like in Python syntax.
- **T (Template)**: The HTML skeleton containing placeholders (`{{ variable }}`).
- **V (View)**: The Python function that handles the incoming request, talks to the Models, picks a Template, fills in the data, and returns the response.

---

## Chapter 2: Project Anatomy

If you look at the directory structure of MoodMate:
```
MHEWS/
├── manage.py
├── moodmate/          <-- The Project Configuration Folder
├── accounts/          <-- App 1: Login, Users, Groups
├── checkin/           <-- App 2: Questions, Scoring, Daily Decks
├── alerts/            <-- App 3: HR Referrals & Auto-alerts
├── dashboards/        <-- App 4: HR & Medical dashboards
├── config_app/        <-- App 5: Admin settings
├── static/            <-- CSS, JavaScript, Images
└── templates/         <-- HTML files
```

### Why does Django split things into "Apps"?
A **Project** is your entire website (`moodmate`).  
An **App** is a self-contained module that does **one specific job**.
- `accounts` only cares about who the user is and what role they have.
- `checkin` only cares about recording answers and calculating scores.
- `dashboards` only cares about presenting data to HR and Medical teams.

*Why is this good?* If you want to build another project tomorrow that needs the same check-in system, you can literally copy the `checkin/` folder into your new project!

---

## Chapter 3: The Brain of Django — `settings.py` & URLs

### 1. `moodmate/settings.py`
Every Django project has a central settings file. Let's inspect the most important lines in our project:

```python
# moodmate/settings.py

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    # ...
    # Our custom apps:
    'accounts',
    'checkin',
    'alerts',
    'dashboards',
    'config_app',
]
```
> **Student Rule**: If you create a new app using `python manage.py startapp myapp`, Django **will ignore it completely** until you add `'myapp'` to `INSTALLED_APPS`.

```python
AUTH_USER_MODEL = 'accounts.User'
```
By default, Django comes with a built-in user model (username, password, email). But MoodMate needed every user to have a **role** (`employee`, `hr`, `medical`, `admin`) and belong to a **Group**. By writing `AUTH_USER_MODEL = 'accounts.User'`, we told Django: *"Don't use your default user table; use our custom `User` class defined in `accounts/models.py`."*

---

### 2. The Traffic Policeman: `urls.py`
When someone visits `http://127.0.0.1:8000/hr/`, Django opens `moodmate/urls.py` to see where to send them:

```python
# moodmate/urls.py
from django.urls import path, include

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', login_view, name='home'),
    path('', include('accounts.urls')),
    path('', include('checkin.urls')),
    path('', include('alerts.urls')),
    path('', include('dashboards.urls')),
    path('', include('config_app.urls')),
]
```
Notice `include(...)`. This is called **URL Delegation**. Instead of putting 50 URLs in one giant file, `moodmate/urls.py` delegates traffic to each app's own `urls.py`.

Inside `dashboards/urls.py`:
```python
path('hr/', hr_views.hr_dashboard, name='hr_dashboard'),
```
Now Django knows: if the URL is `/hr/`, call the Python function `hr_dashboard` inside `dashboards/hr_views.py`.

---

## Chapter 4: The 'M' in MTV — Models and the Database

In old-school programming, to save a user to a database, you had to write raw SQL:
`INSERT INTO users (username, role) VALUES ('harsh', 'admin');`

Django uses an **ORM (Object-Relational Mapper)**. It allows you to write Python classes, and Django automatically writes and executes the SQL for you.

### Looking at `accounts/models.py`
```python
from django.db import models
from django.contrib.auth.models import AbstractUser

class Group(models.Model):
    name = models.CharField(max_length=50, unique=True)

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('medical', 'Medical'),
        ('hr', 'HR'),
        ('employee', 'Employee'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True)
```

#### What do these lines mean?
1. `class User(AbstractUser)`: Inherits all of Django's battle-tested password hashing and login features, but adds two fields: `role` and `group`.
2. `choices=ROLE_CHOICES`: Tells Django to restrict the `role` field to only these four options.
3. `models.ForeignKey(Group, ...)`: This creates a **One-to-Many Relationship**. One group (e.g., "Engineering") can have many employees, but an employee belongs to one group.
4. `on_delete=models.SET_NULL`: If an admin deletes the "Engineering" group, don't delete the employees! Just set their group field to `NULL`.

### How Migrations Work
Whenever you write or edit a `models.py` file, the database doesn't change automatically. You must run two commands:
1. `python manage.py makemigrations`: Django scans your `models.py` and creates a blueprint file in `migrations/` describing the changes.
2. `python manage.py migrate`: Django executes SQL to update the actual database file (`db.sqlite3`).

---

## Chapter 5: Pure Python Logic — Rotation & Scoring Engine

One common misconception is thinking that all code in Django must be inside views or models. **Great Django projects put business logic into standalone Python files.**

In MoodMate, we created `checkin/questions_data.py`, `checkin/rotation.py`, and `checkin/scoring.py`.

### 1. Hardcoded Questions (`checkin/questions_data.py`)
Instead of making SQL queries every time a question is rendered, we loaded all 100 questions into a Python list of dictionaries:
```python
QUESTIONS = [
    {"id": 1, "text": "Did you feel happy today?", "dimension": "mood", "polarity": "positive"},
    {"id": 3, "text": "Did you feel low or sad today?", "dimension": "mood", "polarity": "negative"},
    # ...
]
QUESTIONS_BY_ID = {q["id"]: q for q in QUESTIONS}
```
Looking up a question by ID is now instantaneous in memory: `QUESTIONS_BY_ID[1]`.

### 2. The Rotation Deck (`checkin/rotation.py`)
Each employee gets 5 questions per day without repeating until all 100 are exhausted.

```python
def draw_questions_for_user(user):
    deck, _ = EmployeeDeck.objects.get_or_create(user=user)
    
    # If the user reached the end of the 100 questions, reshuffle!
    if not deck.order or (deck.cursor + 5 > len(deck.order)):
        new_order = list(ALL_QUESTION_IDS)
        random.shuffle(new_order)
        deck.order = new_order
        deck.cursor = 0
        deck.cycle += 1
        deck.save()
        
    picked_ids = deck.order[deck.cursor : deck.cursor + 5]
    deck.cursor += 5
    deck.save()
    return picked_ids
```

#### How did we stop the "Page Refresh Bug"?
If an employee opened the check-in form, answered 2 questions, and refreshed the page, a naive app would draw 5 *new* questions and waste the previous ones.
We solved this with `PendingDraw`:
```python
pending, created = PendingDraw.objects.get_or_create(
    user=user,
    date=today,
    defaults={'question_ids': draw_questions_for_user(user)}
)
```
`get_or_create` asks the database: *"Did we already draw questions for this user on today's date?"*
- If **No**: Run `draw_questions_for_user(user)` and save them.
- If **Yes**: Just return the existing IDs! Refreshing the browser 100 times will return the exact same 5 questions.

### 3. The Scoring Engine (`checkin/scoring.py`)
The specification had a strict **anti-bug rule**: do not use a `reverse=True/False` boolean flag because humans easily make inverted truthy mistakes.

Instead, we used explicit polarity strings:
```python
if polarity == 'positive':
    pv = val          # 5 stays 5 (Feeling great is good)
else:
    pv = 6 - val      # 5 becomes 1 (Feeling very stressed is bad!)
```
- If you answer `5` to *"Did you feel happy today?"* (`positive`): score is `5`.
- If you answer `5` to *"Did you feel overwhelmed?"* (`negative`): score is `6 - 5 = 1`.
- If you answer `1` to *"Did you feel overwhelmed?"* (`negative`): score is `6 - 1 = 5`.

Simple arithmetic, completely immune to boolean inversion bugs!

---

## Chapter 6: The 'V' in MTV — Views (The Decision Makers)

A view is just a Python function that takes `request` as an argument and returns a `response`.

Let's look at `accounts/views.py`:
```python
def login_view(request):
    # 1. If user is already logged in, don't show the login form!
    if request.user.is_authenticated:
        return redirect_by_role(request.user)

    # 2. If the user clicked "Submit" on the form
    if request.method == 'POST':
        u = request.POST.get('username', '').strip()
        p = request.POST.get('password', '')
        
        # Check username and password against the database
        user = authenticate(request, username=u, password=p)
        
        if user is not None:
            auth_login(request, user) # Creates a session cookie
            return redirect_by_role(user)
        else:
            messages.error(request, "Invalid username or password.")

    # 3. If they just loaded the page (GET request), show login.html
    return render(request, 'accounts/login.html')
```

### The Magic of `GET` vs `POST`
- **`GET`**: The user is asking to **read** data. *"Give me the login page."*
- **`POST`**: The user is submitting data to **change** something. *"Here is my username and password, log me in."*

---

## Chapter 7: Security & Access — Decorators and Roles

MoodMate has 4 roles: `admin`, `medical`, `hr`, and `employee`.
How do we stop an employee from typing `/medical/` into their browser URL bar and viewing everyone's confidential health files?

We wrote a custom **Python Decorator** in `accounts/decorators.py`:

```python
def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            # Check 1: Is user logged in?
            if not request.user.is_authenticated:
                return redirect('login')
                
            # Check 2: Does user have permission?
            if request.user.role not in allowed_roles and not request.user.is_superuser:
                messages.error(request, "You do not have permission to access that page.")
                return redirect('employee_checkin')
                
            # If all checks pass, run the view!
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
```

### How to use it:
Now, protecting any view requires just one line of code above the function:
```python
@role_required('medical', 'admin')
def medical_dashboard(request):
    # Only medical or admin can ever reach this line!
    ...
```

---

## Chapter 8: The 'T' in MTV — Templates and UI

Django uses the **Django Template Language (DTL)**. It allows you to inject Python variables and logic directly into HTML.

### 1. Template Inheritance (`base.html`)
Instead of copy-pasting the navbar and footer into every single HTML file, we create a master layout in `templates/base.html`:

```html
<!-- templates/base.html -->
<!DOCTYPE html>
<html>
<head>
  <title>{% block title %}MoodMate{% endblock %}</title>
</head>
<body>
  <nav class="navbar">
    <!-- Navbar code here -->
  </nav>

  <main class="container">
    {% block content %}
      <!-- Child pages insert their content here! -->
    {% endblock %}
  </main>
</body>
</html>
```

Now, any child page (like `checkin/form.html`) just writes:
```html
{% extends 'base.html' %}

{% block title %}Daily Check-in{% endblock %}

{% block content %}
  <h2>How are you feeling today?</h2>
  <!-- Form contents -->
{% endblock %}
```
This is the **DRY (Don't Repeat Yourself)** principle.

### 2. Passing Data from View to Template
In `checkin/views.py`:
```python
return render(request, 'checkin/me.html', {
    'streak': streak,
    'latest': latest,
})
```
In `checkin/me.html`:
```html
<p>Your current streak is: {{ streak }} days!</p>
{% if latest %}
  <p>Latest score: {{ latest.score }}</p>
{% endif %}
```
- `{{ variable }}`: Prints the variable.
- `{% if ... %}` / `{% for ... %}`: Runs conditional logic or loops over items.

### 3. What is `{% csrf_token %}`?
Inside every form in our templates, you will see:
```html
<form method="POST">
  {% csrf_token %}
  ...
```
**CSRF** stands for *Cross-Site Request Forgery*. It is a security vulnerability where a malicious site tricks a user's browser into performing an action on another site without their knowledge.  
Django automatically generates a unique secret token. If a `POST` request arrives without this token, Django rejects it immediately. **Always include `{% csrf_token %}` in every POST form.**

---

## Chapter 9: The Journey of a Click (Tracing a Request)

Let's trace what happens when an employee takes their daily check-in:

1. **The User Action**: The employee opens `http://127.0.0.1:8000/checkin/`.
2. **URL Routing**: `moodmate/urls.py` &rarr; `checkin/urls.py` &rarr; points to `views.checkin_view`.
3. **Security Check**: `@role_required('employee', 'admin')` confirms the user is logged in and has the `employee` role.
4. **Logic Execution**:
   - `checkin_view` asks `PendingDraw` for today's 5 questions.
   - It renders `checkin/form.html` with the questions and the 5 emojis.
5. **Form Submission**: The employee picks 5 emojis and clicks **"Submit"**.
6. **Data Processing**:
   - The browser sends a `POST` request with the ratings: `question_1=5`, `question_15=2`, etc.
   - `calculate_checkin_score()` normalizes negative polarities (`6 - v`), computes the weighted score (e.g. `82.5`), and classifies the risk (`green`).
   - `CheckIn.objects.create(...)` writes the new row to SQLite.
   - `check_and_trigger_auto_alert()` checks if the employee has 3 consecutive red days.
7. **Redirection**: The view returns `redirect('employee_me')`.
8. **The Result**: The browser loads `/me/` and displays the updated Chart.js wellbeing trend line!

---

## Chapter 10: Django Student Cheatsheet

| Command / Concept | What it does |
|---|---|
| `python -m django startproject name .` | Creates a new Django project in the current directory. |
| `python manage.py startapp name` | Creates a new self-contained app inside the project. |
| `python manage.py makemigrations` | Prepares SQL blueprints for changes in `models.py`. |
| `python manage.py migrate` | Applies blueprints and updates the database tables. |
| `python manage.py createsuperuser` | Creates an administrator account. |
| `python manage.py runserver` | Starts the local development web server. |
| `Model.objects.all()` | Retrieves all rows from a database table. |
| `Model.objects.filter(field=val)` | Retrieves matching rows (SQL `WHERE`). |
| `Model.objects.get(id=1)` | Retrieves a single row (fails if not found). |
| `Model.objects.get_or_create(...)` | Gets the object if it exists; creates it if it doesn't. |
| `redirect('route_name')` | Instructs the browser to go to another URL. |
| `render(request, 'page.html', ctx)` | Injects context data into an HTML template and returns it. |

---

### 🎓 Summary
You now understand how Models, Views, Templates, URLs, Decorators, and Business Logic work together in a production-style Django project. 

Feel free to keep this file open as your personal reference guide whenever you're writing or modifying Django code!
