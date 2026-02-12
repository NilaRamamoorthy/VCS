from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse

from applications.models import JobApplication
from notifications.models import Notification
from .models import Meeting
from .forms import MeetingScheduleForm


# ----------------------
# Admin check helper
# ----------------------
def is_admin(user):
    return user.is_authenticated and user.is_staff


# ----------------------
# Admin: Shortlisted queue (all consultants)
# ----------------------
@login_required
@user_passes_test(is_admin)
def shortlisted_queue(request):
    # Only shortlisted applications
    apps = JobApplication.objects.filter(status="shortlisted").select_related("job", "candidate", "job__posted_by")

    return render(request, "meetings/shortlisted_queue.html", {
        "apps": apps,
    })


# ----------------------
# Admin: Schedule meeting for a shortlisted application
# ----------------------
@login_required
@user_passes_test(is_admin)
def schedule_meeting(request, app_id):
    app = get_object_or_404(
        JobApplication.objects.select_related("job", "candidate", "job__posted_by"),
        id=app_id,
        status="shortlisted"
    )

    meeting = Meeting.objects.filter(application=app).first()

    if request.method == "POST":
        form = MeetingScheduleForm(request.POST, instance=meeting)
        if form.is_valid():
            m = form.save(commit=False)
            m.application = app
            m.scheduled_by = request.user
            m.status = "scheduled"
            m.save()

            # ----------------------
            # Notify candidate
            # ----------------------
            Notification.objects.create(
                user=app.candidate,
                notif_type="meeting_update",
                title="Meeting scheduled",
                message=f"Meeting scheduled for {app.job.title} on {m.scheduled_at.strftime('%d %b %Y, %I:%M %p')}",
                url=reverse("meetings:my_meetings"),
            )

            # ----------------------
            # Notify consultant (job owner)
            # ----------------------
            if app.job.posted_by:
                Notification.objects.create(
                    user=app.job.posted_by,
                    notif_type="meeting_update",
                    title="Meeting scheduled (shortlisted candidate)",
                    message=f"Meeting scheduled for {app.candidate.display_name or app.candidate.username} ({app.job.title})",
                    url=reverse("meetings:consultant_meetings"),
                )

            messages.success(request, "Meeting scheduled successfully.")
            return redirect("meetings:shortlisted_queue")

    else:
        form = MeetingScheduleForm(instance=meeting)

    return render(request, "meetings/schedule_meeting.html", {
        "app": app,
        "form": form,
        "meeting": meeting,
    })


# ----------------------
# Candidate: My meetings
# ----------------------
@login_required
def my_meetings(request):
    if request.user.role != "candidate":
        return redirect("dashboard_redirect")

    meetings = Meeting.objects.filter(application__candidate=request.user).select_related("application", "application__job")
    return render(request, "meetings/my_meetings.html", {"meetings": meetings})


# ----------------------
# Consultant: Meetings for my jobs
# ----------------------
@login_required
def consultant_meetings(request):
    if request.user.role != "consultant":
        return redirect("dashboard_redirect")

    meetings = Meeting.objects.filter(application__job__posted_by=request.user).select_related("application", "application__candidate", "application__job")
    return render(request, "meetings/consultant_meetings.html", {"meetings": meetings})


