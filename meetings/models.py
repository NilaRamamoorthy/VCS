from django.db import models
from django.conf import settings
from applications.models import JobApplication


class Meeting(models.Model):

    STATUS_CHOICES = (
        ("scheduled", "Scheduled"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    )

    # ----------------------
    # Link meeting to an application
    # ----------------------
    application = models.OneToOneField(
        JobApplication,
        on_delete=models.CASCADE,
        related_name="meeting"
    )

    # ----------------------
    # Meeting details set by Admin
    # ----------------------
    scheduled_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=30)
    meeting_link = models.URLField(blank=True)  # later Zoom/Google
    notes = models.TextField(blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="scheduled")

    # ----------------------
    # Track admin who scheduled it
    # ----------------------
    scheduled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="scheduled_meetings"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Meeting - {self.application.job.title} - {self.application.candidate.username}"
