from django.utils import timezone
from config_app.models import Setting
from alerts.models import Alert
from .questions_data import QUESTIONS_BY_ID
from .recommendations import RECS
from .models import CheckIn

def calculate_checkin_score(answers_data):
    """
    answers_data is a list of dicts: [{'question_id': int, 'value': int 1..5}, ...]
    Rule-based, 0-100 scoring based strictly on today's 5 answers.
    Anti-bug rule: polarity == 'positive' -> pv = v, polarity == 'negative' -> pv = 6 - v.
    """
    setting = Setting.load()
    weights = setting.dimension_weights or {}

    # 1. Normalize answers and group per dimension
    dim_values = {}
    for item in answers_data:
        qid = item['question_id']
        val = int(item['value'])
        q_info = QUESTIONS_BY_ID.get(qid)
        if not q_info:
            continue
            
        polarity = q_info.get('polarity', 'positive')
        # Normalization
        if polarity == 'positive':
            pv = val
        else:
            pv = 6 - val
            
        dim = q_info['dimension']
        dim_values.setdefault(dim, []).append(pv)

    # 2. Per-dimension average
    dim_scores = {}
    for dim, vals in dim_values.items():
        dim_scores[dim] = sum(vals) / len(vals) # range 1..5

    # 3. Overall weighted score
    total_weight = 0.0
    weighted_sum = 0.0
    for dim, score in dim_scores.items():
        w = float(weights.get(dim, 1.0))
        weighted_sum += score * w
        total_weight += w

    if total_weight > 0:
        overall_val = weighted_sum / total_weight
    else:
        overall_val = 3.0

    # Scale 1..5 to 0..100
    final_score = round(((overall_val - 1.0) / 4.0) * 100.0, 1)
    final_score = max(0.0, min(100.0, final_score))

    # 4. Risk classification
    if final_score < setting.red_threshold:
        risk = 'red'
    elif final_score < setting.amber_threshold:
        risk = 'amber'
    else:
        risk = 'green'

    # 5. Recommendation: pick lowest dimension
    lowest_dim = min(dim_scores.keys(), key=lambda d: dim_scores[d]) if dim_scores else 'mood'
    recommendations = RECS.get(lowest_dim, RECS['mood'])[:2]

    return {
        'score': final_score,
        'risk': risk,
        'dim_scores': dim_scores,
        'lowest_dim': lowest_dim,
        'recommendations': recommendations
    }

def check_and_trigger_auto_alert(user):
    """
    If the last N check-ins (incl. today) are all 'red', create Alert(kind='auto') once per day.
    """
    setting = Setting.load()
    n = setting.red_consecutive_days

    recent_checkins = list(CheckIn.objects.filter(user=user).order_by('-date')[:n])
    if len(recent_checkins) >= n and all(c.risk == 'red' for c in recent_checkins):
        today = timezone.localdate()
        # Avoid duplicate auto-alert created on the same day
        already_alerted = Alert.objects.filter(
            user=user,
            kind='auto',
            created__date=today
        ).exists()
        if not already_alerted:
            Alert.objects.create(
                user=user,
                kind='auto',
                reason=f"System auto-alert: {n} consecutive red days."
            )
