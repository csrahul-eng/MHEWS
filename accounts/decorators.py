from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages

def role_required(*allowed_roles):
    """
    Decorator for views to enforce user roles.
    Allowed roles: 'admin', 'medical', 'hr', 'employee'
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('login')
            if request.user.role not in allowed_roles and not request.user.is_superuser:
                messages.error(request, "You do not have permission to access that page.")
                # Redirect user to their natural home page
                if request.user.role == 'employee':
                    return redirect('employee_checkin')
                elif request.user.role == 'hr':
                    return redirect('hr_dashboard')
                elif request.user.role == 'medical':
                    return redirect('medical_dashboard')
                elif request.user.role == 'admin':
                    return redirect('admin_users')
                return redirect('login')
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
