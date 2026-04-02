import json
import logging
from datetime import datetime
from django.conf import settings
from django.utils.dateparse import parse_datetime
from openai import OpenAI
from .models import Event

logger = logging.getLogger(__name__)

def get_llm_client():
    return OpenAI(
        base_url=settings.LLM_BASE_URL,
        api_key=settings.OPENAI_API_KEY,
    )

def check_conflicts(start_time, end_time):
    """
    Checks if there are any events overlap with the given time range.
    Returns a list of conflicting events.
    """
    # Simple overlap check: (StartA <= EndB) and (EndA >= StartB)
    conflicts = Event.objects.filter(
        start_time__lt=end_time,
        end_time__gt=start_time
    )
    return conflicts

def parse_intent(text):
    """
    Uses LLM to extract event details from text using JSON mode.
    """
    client = get_llm_client()
    
    current_time_str = datetime.now().isoformat()
    system_prompt = f"""You are a scheduling assistant. The current time is {current_time_str}.
Please extract the event details from the user's message and return ONLY a valid JSON object.
Use EXACTLY the following keys:
- "summary": string (title of the event)
- "start_time": string (ISO 8601 absolute start time derived from relative text)
- "end_time": string (ISO 8601 absolute end time derived from relative text or duration)
- "description": string (Any additional context, leave empty if none)
- "attendee_email": string (Email address if mentioned, else null)

Ensure dates/times are fully resolved absolute ISO 8601 strings (e.g. 2023-10-27T10:00:00).
Do not output anything besides the JSON object.
"""

    try:
        response = client.chat.completions.create(
            model=settings.LLM_MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            response_format={"type": "json_object"}
        )

        content = response.choices[0].message.content
        logger.info(f"Raw LLM Output: {content}")
        
        arguments = json.loads(content)
        return arguments

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse LLM response as JSON: {e}")
        return None
    except Exception as e:
        logger.error(f"Error calling LLM: {e}")
        return None
