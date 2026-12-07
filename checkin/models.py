from django.db import models
from django.conf import settings

class CheckIn(models.Model):
    RISK_CHOICES = (
        ('green', 'Green'),
        ('amber', 'Amber'),
        ('red', 'Red'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='checkins')
    date = models.DateField(auto_now_add=True)
    score = models.FloatField() # 0-100 computed
    risk = models.CharField(max_length=10, choices=RISK_CHOICES)

    class Meta:
        unique_together = ('user', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} - {self.date} ({self.score})"

class Answer(models.Model):
    checkin = models.ForeignKey(CheckIn, on_delete=models.CASCADE, related_name='answers')
    question_id = models.PositiveIntegerField() # 1 to 100 pointing to questions_data.py
    value = models.PositiveSmallIntegerField() # 1 to 5

    def __str__(self):
        return f"CheckIn #{self.checkin_id} Q{self.question_id}={self.value}"

class EmployeeDeck(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='deck')
    order = models.JSONField(default=list) # shuffled question IDs [1..100]
    cursor = models.PositiveIntegerField(default=0)
    cycle = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"Deck for {self.user.username} (cursor={self.cursor}, cycle={self.cycle})"

class PendingDraw(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pending_draws')
    date = models.DateField(auto_now_add=True)
    question_ids = models.JSONField(default=list) # exactly 5 question IDs

    class Meta:
        unique_together = ('user', 'date')

    def __str__(self):
        return f"PendingDraw for {self.user.username} on {self.date}"
