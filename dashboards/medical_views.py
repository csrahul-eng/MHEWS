from django.shortcuts import render, get_object_or_404
from django.contrib.auth import get_user_model
from accounts.decorators import role_required
from alerts.models import Alert
from checkin.models import CheckIn, Answer
from checkin.questions_data import QUESTIONS_BY_ID

User = get_user_model()

@role_required('medical', 'admin')
def medical_dashboard(request):
    employees = User.objects.filter(role='employee').select_related('group')
    employee_data = []

    for emp in employees:
        latest = CheckIn.objects.filter(user=emp).order_by('-date').first()
        active_alerts = Alert.objects.filter(user=emp, resolved=False).count()
        employee_data.append({
            'user': emp,
            'group': emp.group.name if emp.group else 'No Group',
            'latest_score': latest.score if latest else None,
            'latest_risk': latest.risk if latest else None,
            'latest_date': latest.date if latest else None,
            'active_alerts': active_alerts,
        })

    return render(request, 'dashboards/medical_dashboard.html', {
        'employee_data': employee_data,
    })

@role_required('medical', 'admin')
def medical_alerts(request):
    alerts = Alert.objects.select_related('user', 'user__group').order_by('resolved', '-created')
    return render(request, 'dashboards/medical_alerts.html', {
        'alerts': alerts,
    })

@role_required('medical', 'admin')
def medical_employee_detail(request, user_id):
    employee = get_object_or_404(User, id=user_id, role='employee')
    checkins = CheckIn.objects.filter(user=employee).order_by('-date')

    # Detailed history with answers
    history_cards = []
    for c in checkins:
        answers = Answer.objects.filter(checkin=c)
        ans_list = []
        for a in answers:
            q = QUESTIONS_BY_ID.get(a.question_id, {'text': f"Question #{a.question_id}", 'dimension': 'unknown', 'polarity': 'positive'})
            ans_list.append({
                'text': q['text'],
                'dimension': q['dimension'],
                'polarity': q['polarity'],
                'value': a.value,
            })
        history_cards.append({
            'checkin': c,
            'answers': ans_list
        })

    alerts = Alert.objects.filter(user=employee).order_by('-created')

    return render(request, 'dashboards/medical_detail.html', {
        'employee': employee,
        'history_cards': history_cards,
        'alerts': alerts,
    })
