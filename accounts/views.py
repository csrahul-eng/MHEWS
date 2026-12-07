from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib import messages

def login_view(request):
    if request.user.is_authenticated:
        return redirect_by_role(request.user)

    if request.method == 'POST':
        u = request.POST.get('username', '').strip()
        p = request.POST.get('password', '')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            auth_login(request, user)
            return redirect_by_role(user)
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'accounts/login.html')

def logout_view(request):
    auth_logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')

def redirect_by_role(user):
    if user.is_superuser or user.role == 'admin':
        return redirect('admin_users')
    elif user.role == 'medical':
        return redirect('medical_dashboard')
    elif user.role == 'hr':
        return redirect('hr_dashboard')
    else:
        return redirect('employee_checkin')
