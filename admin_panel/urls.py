from django.urls import path
from . import views

app_name = "admin_panel"

urlpatterns = [
    path("", views.admin_home, name="home"),
     path("meetings/", views.meetings_dashboard, name="meetings_dashboard"),
    path("meetings/<int:meeting_id>/update/", views.update_meeting_status, name="update_meeting_status"),
    path("meetings/<int:meeting_id>/finalize/", views.finalize_application, name="finalize_application"),
]
