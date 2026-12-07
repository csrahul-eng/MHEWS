from django.db import models
from django.conf import settings

class Alert(models.Model):
    KIND_CHOICES = (
        ('auto', 'Auto Alert (Consecutive Red)'),
        ('referral', 'HR Referral'),
    )
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='alerts')
    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    reason = models.TextField(blank=True) # Reason supplied by HR if referral
    created = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created']

    def __str__(self):
        return f"Alert ({self.kind}) for {self.user.username} - Resolved: {self.resolved}"
