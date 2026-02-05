from django.db import models

class Event(models.Model):
    summary = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    attendee_email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return f"{self.summary} ({self.start_time})"
