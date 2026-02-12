from django import forms
from .models import Meeting


class MeetingScheduleForm(forms.ModelForm):
    class Meta:
        model = Meeting
        fields = ["scheduled_at", "duration_minutes", "meeting_link", "notes"]

        widgets = {
            "scheduled_at": forms.DateTimeInput(attrs={"type": "datetime-local", "class": "form-control"}),
            "duration_minutes": forms.NumberInput(attrs={"class": "form-control", "min": 15, "max": 120}),
            "meeting_link": forms.URLInput(attrs={"class": "form-control", "placeholder": "Optional meeting link"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Optional notes"}),
        }
