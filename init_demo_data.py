import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'moodmate.settings')
django.setup()

from accounts.models import User, Group
from config_app.models import Setting

# 1. Initialize Global Settings
Setting.load()

# 2. Initialize Groups
g_eng, _ = Group.objects.get_or_create(name='Engineering')
g_sales, _ = Group.objects.get_or_create(name='Sales')

# 3. Create Admin
admin_user = User.objects.filter(username='admin').first()
if not admin_user:
    User.objects.create_superuser('admin', 'admin@example.com', 'Admin@MoodMate2026!', role='admin')
else:
    admin_user.set_password('Admin@MoodMate2026!')
    admin_user.role = 'admin'
    admin_user.is_superuser = True
    admin_user.is_staff = True
    admin_user.save()

# 4. Create Medical
med_user = User.objects.filter(username='medical1').first()
if not med_user:
    User.objects.create_user('medical1', password='password123', role='medical')
else:
    med_user.set_password('password123')
    med_user.role = 'medical'
    med_user.save()

# 5. Create HR
hr_user = User.objects.filter(username='hr_eng').first()
if not hr_user:
    User.objects.create_user('hr_eng', password='password123', role='hr', group=g_eng)
else:
    hr_user.set_password('password123')
    hr_user.role = 'hr'
    hr_user.group = g_eng
    hr_user.save()

# 6. Create Employees (emp_eng_1, emp_eng_2, emp_eng_3)
for i in range(1, 4):
    u_name = f'emp_eng_{i}'
    emp_user = User.objects.filter(username=u_name).first()
    if not emp_user:
        User.objects.create_user(u_name, password='password123', role='employee', group=g_eng)
    else:
        emp_user.set_password('password123')
        emp_user.role = 'employee'
        emp_user.group = g_eng
        emp_user.save()

print("MoodMate demo accounts and groups initialized successfully!")
