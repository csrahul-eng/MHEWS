import json
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib import messages
from accounts.decorators import role_required
from config_app.models import Setting
from .rotation import get_today_questions
from .scoring import calculate_checkin_score, check_and_trigger_auto_alert
from .models import CheckIn, Answer
from .recommendations import RECS
from .questions_data import QUESTIONS_BY_ID

@role_required('employee', 'admin')
def checkin_view(request):
    user = request.user
    today = timezone.localdate()

    # Check if already submitted today
    existing_checkin = CheckIn.objects.filter(user=user, date=today).first()
    if existing_checkin:
        return redirect('employee_me')

    setting = Setting.load()
    questions = get_today_questions(user)

    if request.method == 'POST':
        answers_data = []
        all_answered = True

        for q in questions:
            field_name = f"question_{q['id']}"
            val = request.POST.get(field_name)
            if not val or not val.isdigit() or int(val) not in [1, 2, 3, 4, 5]:
                all_answered = False
                break
            answers_data.append({
                'question_id': q['id'],
                'value': int(val)
            })

        if not all_answered:
            messages.error(request, "Please rate all 5 questions before submitting.")
        else:
            # Score checkin
            calc = calculate_checkin_score(answers_data)
            checkin = CheckIn.objects.create(
                user=user,
                score=calc['score'],
                risk=calc['risk']
            )
            for a in answers_data:
                Answer.objects.create(
                    checkin=checkin,
                    question_id=a['question_id'],
                    value=a['value']
                )

            # Trigger auto-alert if red consecutive condition met
            check_and_trigger_auto_alert(user)

            messages.success(request, f"Daily check-in completed! Your score today is {calc['score']}.")
            return redirect('employee_me')

    # Prepare emoji choices
    emojis = setting.default_emoji_set or ["😫", "😕", "😐", "🙂", "😄"]
    emoji_choices = list(zip([1, 2, 3, 4, 5], emojis))

    return render(request, 'checkin/form.html', {
        'questions': questions,
        'emoji_choices': emoji_choices,
        'today': today,
    })

@role_required('employee', 'admin')
def me_view(request):
    user = request.user
    checkins = list(CheckIn.objects.filter(user=user).order_by('date'))
    latest = checkins[-1] if checkins else None

    # Calculate streak (consecutive days ending yesterday or today)
    streak = 0
    if checkins:
        dates = sorted([c.date for c in checkins], reverse=True)
        cur = timezone.localdate()
        # if latest check-in is today or yesterday
        if dates[0] == cur or dates[0] == cur - timezone.timedelta(days=1):
            check_date = dates[0]
            for d in dates:
                if d == check_date:
                    streak += 1
                    check_date -= timezone.timedelta(days=1)
                else:
                    break

    # Recommendations based on latest checkin
    recs = []
    if latest:
        # Find lowest dimension in latest checkin's answers
        answers = Answer.objects.filter(checkin=latest)
        dim_totals = {}
        for a in answers:
            q = QUESTIONS_BY_ID.get(a.question_id)
            if q:
                polarity = q.get('polarity', 'positive')
                pv = a.value if polarity == 'positive' else (6 - a.value)
                dim_totals.setdefault(q['dimension'], []).append(pv)
        
        if dim_totals:
            lowest_dim = min(dim_totals.keys(), key=lambda d: sum(dim_totals[d]) / len(dim_totals[d]))
            recs = RECS.get(lowest_dim, RECS['mood'])[:2]
        else:
            recs = RECS['mood'][:2]

    # Chart data (dates and scores)
    chart_dates = [c.date.strftime("%b %d") for c in checkins]
    chart_scores = [c.score for c in checkins]

    return render(request, 'checkin/me.html', {
        'checkins': checkins,
        'latest': latest,
        'streak': streak,
        'recs': recs,
        'chart_dates_json': json.dumps(chart_dates),
        'chart_scores_json': json.dumps(chart_scores),
    })
