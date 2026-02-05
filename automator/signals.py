from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Event
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=Event)
def notify_user(sender, instance, created, **kwargs):
    if created:
        # Simulates sending an email or notification
        message = f"NOTIFICATION: Event '{instance.summary}' scheduled for {instance.start_time}."
        print(f"\n>>> {message} <<<\n")
        logger.info(message)
