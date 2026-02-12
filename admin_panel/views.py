from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render
from django.db.models import Count

from jobs.models import Job
from applications.models import JobApplication
from meetings.models import Meeting
from users.models import CustomUser


# ----------------------
# Admin check helper
# ----------------------
def is_admin(user):
    return user.is_authenticated and user.is_staff


# ----------------------
# Admin dashboard home
# ----------------------
@login_required
@user_passes_test(is_admin)
def admin_home(request):
    stats = {
        "total_users": CustomUser.objects.count(),
        "candidates": CustomUser.objects.filter(role="candidate").count(),
        "consultants": CustomUser.objects.filter(role="consultant").count(),
        "jobs": Job.objects.count(),
        "applications": JobApplication.objects.count(),
        "shortlisted": JobApplication.objects.filter(status="shortlisted").count(),
        "meetings": Meeting.objects.count(),
        "meetings_scheduled": Meeting.objects.filter(status="scheduled").count(),
    }

    return render(request, "admin_panel/home.html", {"stats": stats})


from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import render, get_object_or_404, redirect
from meetings.models import Meeting
from applications.models import JobApplication
from notifications.utils import create_notification

# ----------------------
# Only admin users
# ----------------------
def admin_required(view_func):
    return user_passes_test(lambda u: u.is_staff)(view_func)


# ----------------------
# Admin: View all meetings
# ----------------------
@admin_required
def meetings_dashboard(request):

    meetings = Meeting.objects.select_related(
        "application",
        "application__candidate",
        "application__job"
    ).order_by("-scheduled_at")

    return render(request, "admin_panel/meetings_dashboard.html", {
        "meetings": meetings
    })


# ----------------------
# Admin: Update meeting status
# ----------------------
@admin_required
def update_meeting_status(request, meeting_id):

    meeting = get_object_or_404(Meeting, id=meeting_id)

    action = request.POST.get("action")

    if action == "complete":
        meeting.status = "completed"
        meeting.save()

        # ----------------------
        # Notify candidate
        # ----------------------
        create_notification(
            user=meeting.application.candidate,
            message=f"Your interview for {meeting.application.job.title} has been completed.",
            link="/meetings/my/"
        )

    elif action == "cancel":
        meeting.status = "cancelled"
        meeting.save()

    return redirect("admin_panel:meetings_dashboard")


# ----------------------
# Admin: Final decision
# ----------------------
@admin_required
def finalize_application(request, meeting_id):

    meeting = get_object_or_404(Meeting, id=meeting_id)
    decision = request.POST.get("decision")

    app = meeting.application

    if decision in ["selected", "rejected"]:
        app.status = decision
        app.save()

        create_notification(
            user=app.candidate,
            message=f"You have been {decision} for {app.job.title}.",
            link="/applications/mine/"
        )

    return redirect("admin_panel:meetings_dashboard")
