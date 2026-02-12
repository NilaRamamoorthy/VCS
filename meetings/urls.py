from django.urls import path
from . import views

app_name = "meetings"

urlpatterns = [
    # Admin
    path("admin/shortlisted/", views.shortlisted_queue, name="shortlisted_queue"),
    path("admin/schedule/<int:app_id>/", views.schedule_meeting, name="schedule_meeting"),

    # Candidate
    path("mine/", views.my_meetings, name="my_meetings"),

    # Consultant
    path("consultant/", views.consultant_meetings, name="consultant_meetings"),
]
