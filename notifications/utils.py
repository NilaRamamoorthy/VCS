from .models import Notification

# ----------------------
# Create a notification
# ----------------------
def create_notification(user, message, link=""):
    Notification.objects.create(
        user=user,
        message=message,
        link=link
    )
