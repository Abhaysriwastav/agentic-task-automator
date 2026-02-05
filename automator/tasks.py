from celery import shared_task
from django.conf import settings
from .services import parse_intent, check_conflicts
from .models import Event
import logging

logger = logging.getLogger(__name__)

@shared_task
def process_incoming_message(text):
    logger.info(f"Processing message: {text}")
    
    event_data = parse_intent(text)
    
    if not event_data:
        logger.error("Could not extract event data from message.")
        return "Failed to extract event data"

    logger.info(f"Extracted data: {event_data}")
    
    start_time = event_data.get('start_time')
    end_time = event_data.get('end_time')
    
    if not start_time or not end_time:
         logger.error("Missing start or end time.")
         return "Missing time data"

    # Check conflicts
    conflicts = check_conflicts(start_time, end_time)
    if conflicts.exists():
        msg = f"Conflict detected with {conflicts.count()} events. Scheduling aborted."
        logger.warning(msg)
        return msg

    # Create Event
    event = Event.objects.create(
        summary=event_data.get('summary'),
        description=event_data.get('description', ''),
        start_time=start_time,
        end_time=end_time,
        attendee_email=event_data.get('attendee_email')
    )
    
    logger.info(f"Event created: {event}")
    return f"Event created: {event.id}"
