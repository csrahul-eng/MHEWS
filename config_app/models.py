from django.db import models

class Setting(models.Model):
    red_threshold = models.PositiveIntegerField(default=40)
    amber_threshold = models.PositiveIntegerField(default=70)
    red_consecutive_days = models.PositiveIntegerField(default=3)
    dimension_weights = models.JSONField(default=dict, blank=True)
    default_emoji_set = models.JSONField(default=list, blank=True)

    def save(self, *args, **kwargs):
        # Enforce singleton pattern: always ID=1
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        if created or not obj.default_emoji_set:
            obj.default_emoji_set = ["😫", "😕", "😐", "🙂", "😄"]
            obj.save()
        return obj

    def __str__(self):
        return "MoodMate Global Settings"
