import random
from django.utils import timezone
from .models import EmployeeDeck, PendingDraw
from .questions_data import ALL_QUESTION_IDS, QUESTIONS_BY_ID
from .constants import QUESTIONS_PER_DAY

def draw_questions_for_user(user):
    """
    Picks 5 questions for the user from their deck without repeating until all 100 are used.
    """
    deck, _ = EmployeeDeck.objects.get_or_create(user=user)
    
    # If deck is empty or not enough questions left in this cycle, reshuffle all 100 questions
    if not deck.order or (deck.cursor + QUESTIONS_PER_DAY > len(deck.order)):
        new_order = list(ALL_QUESTION_IDS)
        random.shuffle(new_order)
        deck.order = new_order
        deck.cursor = 0
        deck.cycle += 1
        deck.save()
        
    picked_ids = deck.order[deck.cursor : deck.cursor + QUESTIONS_PER_DAY]
    deck.cursor += QUESTIONS_PER_DAY
    deck.save()
    return picked_ids

def get_today_questions(user):
    """
    Safe getter: returns the exact 5 questions drawn for today.
    Guarded by PendingDraw so refreshing mid-form doesn't burn questions.
    """
    today = timezone.localdate()
    pending, created = PendingDraw.objects.get_or_create(
        user=user,
        date=today,
        defaults={'question_ids': draw_questions_for_user(user)}
    )
    # Return question dictionaries from questions_data
    return [QUESTIONS_BY_ID[qid] for qid in pending.question_ids if qid in QUESTIONS_BY_ID]
