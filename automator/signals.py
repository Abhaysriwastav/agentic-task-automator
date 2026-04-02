from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from .models import Event
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=Event)
def notify_user(sender, instance, created, **kwargs):
    if created:
        # Simulates sending an email or notification locally
        message = f"NOTIFICATION: Event '{instance.summary}' scheduled for {instance.start_time}."
        print(f"\n>>> {message} <<<\n")
        logger.info(message)
        
        # Dispatch Real Email Framework
        recipient = instance.attendee_email
        if recipient:
            subject = f"Invitation: {instance.summary}"
            body = (
                f"Hello,\n\n"
                f"You have been scheduled for an event:\n\n"
                f"Title: {instance.summary}\n"
                f"Start time: {instance.start_time}\n"
                f"End time: {instance.end_time}\n\n"
                f"Details:\n{instance.description or 'No extra details provided.'}\n\n"
                f"Best,\nAgentic Automator"
            )
            try:
                send_mail(
                    subject,
                    body,
                    settings.DEFAULT_FROM_EMAIL,
                    [recipient],
                    fail_silently=False,
                )
                logger.info(f"Email successfully sent to {recipient}")
            except Exception as e:
                logger.error(f"Failed to send email to {recipient}: {e}")
