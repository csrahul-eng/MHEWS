from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from accounts.decorators import role_required
from accounts.models import User, Group
from .models import Setting

@role_required('admin')
def admin_users(request):
    users = User.objects.all().select_related('group').order_by('username')
    groups = Group.objects.all().order_by('name')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create':
            username = request.POST.get('username', '').strip()
            password = request.POST.get('password', '').strip()
            role = request.POST.get('role', 'employee')
            group_id = request.POST.get('group')

            if not username or not password:
                messages.error(request, "Username and password are required.")
            elif User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
            else:
                user = User.objects.create_user(username=username, password=password, role=role)
                if group_id:
                    user.group = Group.objects.filter(id=group_id).first()
                    user.save()
                messages.success(request, f"User {username} created successfully!")
                return redirect('admin_users')

        elif action == 'update':
            user_id = request.POST.get('user_id')
            user = get_object_or_404(User, id=user_id)
            user.role = request.POST.get('role', user.role)
            group_id = request.POST.get('group')
            user.group = Group.objects.filter(id=group_id).first() if group_id else None
            user.save()
            messages.success(request, f"User {user.username} updated.")
            return redirect('admin_users')

    return render(request, 'admin_panel/users.html', {
        'users': users,
        'groups': groups,
    })

@role_required('admin')
def admin_groups(request):
    groups = Group.objects.all().order_by('name')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            Group.objects.get_or_create(name=name)
            messages.success(request, f"Group '{name}' saved.")
            return redirect('admin_groups')
        else:
            messages.error(request, "Group name cannot be empty.")

    return render(request, 'admin_panel/groups.html', {
        'groups': groups,
    })

@role_required('admin')
def admin_settings(request):
    setting = Setting.load()

    if request.method == 'POST':
        try:
            setting.red_threshold = int(request.POST.get('red_threshold', 40))
            setting.amber_threshold = int(request.POST.get('amber_threshold', 70))
            setting.red_consecutive_days = int(request.POST.get('red_consecutive_days', 3))
            emojis_raw = request.POST.get('default_emoji_set', '').strip()
            if emojis_raw:
                setting.default_emoji_set = [e.strip() for e in emojis_raw.split(',') if e.strip()]
            setting.save()
            messages.success(request, "Settings updated successfully.")
            return redirect('admin_settings')
        except ValueError:
            messages.error(request, "Invalid number format for thresholds.")

    return render(request, 'admin_panel/settings.html', {
        'setting': setting,
    })
