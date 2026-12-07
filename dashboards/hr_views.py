import json
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Avg, Count
from accounts.decorators import role_required
from accounts.models import User
from alerts.models import Alert
from checkin.models import CheckIn

@role_required('hr', 'admin')
def hr_dashboard(request):
    user = request.user
    group = user.group

    if not group:
        return render(request, 'dashboards/hr_dashboard.html', {
            'no_group': True,
        })

    # Total employees in this group
    employees = User.objects.filter(role='employee', group=group)
    group_size = employees.count()

    # Rule: k-anonymity lite (group size >= 3)
    if group_size < 3:
        return render(request, 'dashboards/hr_dashboard.html', {
            'group': group,
            'group_size': group_size,
            'k_anonymity_blocked': True,
        })

    # Group check-ins
    emp_ids = list(employees.values_list('id', flat=True))
    group_checkins = CheckIn.objects.filter(user_id__in=emp_ids)

    # Average score
    avg_score = group_checkins.aggregate(Avg('score'))['score__avg']
    avg_score = round(avg_score, 1) if avg_score is not None else 0.0

    # Count of red check-ins in the last 7 days
    red_count = group_checkins.filter(risk='red').count()

    # Group trend line: daily averages over recent days
    daily_stats = (
        group_checkins
        .values('date')
        .annotate(daily_avg=Avg('score'))
        .order_by('date')
    )
    chart_dates = [s['date'].strftime("%b %d") for s in daily_stats]
    chart_scores = [round(s['daily_avg'], 1) for s in daily_stats]

    return render(request, 'dashboards/hr_dashboard.html', {
        'group': group,
        'group_size': group_size,
        'k_anonymity_blocked': False,
        'avg_score': avg_score,
        'red_count': red_count,
        'chart_dates_json': json.dumps(chart_dates),
        'chart_scores_json': json.dumps(chart_scores),
    })

@role_required('hr', 'admin')
def hr_flagged(request):
    user = request.user
    group = user.group

    if not group:
        return render(request, 'dashboards/hr_flagged.html', {'no_group': True})

    employees = User.objects.filter(role='employee', group=group)
    if employees.count() < 3:
        return render(request, 'dashboards/hr_flagged.html', {'k_anonymity_blocked': True, 'group': group})

    # Find employees who currently have recent red checkin or low average
    flagged_list = []
    for emp in employees:
        latest = CheckIn.objects.filter(user=emp).order_by('-date').first()
        if latest and (latest.risk == 'red' or latest.risk == 'amber'):
            # Anonymized short id: Employee #{group}-{short-id}
            short_id = f"{group.name[:3].upper()}-{emp.id:03d}"
            flagged_list.append({
                'emp_id': emp.id,
                'short_code': f"Employee #{short_id}",
                'latest_risk': latest.risk,
                'latest_date': latest.date,
            })

    # Handling the referral form submission (silent -> Medical only)
    if request.method == 'POST':
        target_emp_id = request.POST.get('employee_id')
        reason = request.POST.get('reason', '').strip()

        if target_emp_id and reason:
            target_emp = employees.filter(id=target_emp_id).first()
            if target_emp:
                Alert.objects.create(
                    user=target_emp,
                    kind='referral',
                    reason=f"HR Referral from {group.name}: {reason}"
                )
                messages.success(request, "Employee was quietly referred to the Medical team.")
                return redirect('hr_flagged')
        messages.error(request, "Please provide a valid referral reason.")

    return render(request, 'dashboards/hr_flagged.html', {
        'group': group,
        'flagged_list': flagged_list,
    })
