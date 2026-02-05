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
    Uses LLM to extract event details from text using function calling.
    """
    client = get_llm_client()
    
    tools = [
        {
            "type": "function",
            "function": {
                "name": "schedule_event",
                "description": "Extracts event details to schedule a meeting or task.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "summary": {
                            "type": "string",
                            "description": "The title or summary of the event (e.g., 'Team Sync', 'Dentist Appt')."
                        },
                        "start_time": {
                            "type": "string",
                            "description": "ISO 8601 start time (e.g., '2023-10-27T10:00:00'). Infer the year/date if relative."
                        },
                        "end_time": {
                            "type": "string",
                            "description": "ISO 8601 end time (e.g., '2023-10-27T11:00:00'). If duration is given, calculate end time."
                        },
                        "description": {
                            "type": "string",
                            "description": "Any additional context or description."
                        },
                        "attendee_email": {
                            "type": "string",
                            "description": "Email address of an attendee if mentioned."
                        }
                    },
                    "required": ["summary", "start_time", "end_time"]
                }
            }
        }
    ]

    # Provide current context so the LLM can resolve "next Friday"
    current_time_str = datetime.now().isoformat()
    system_prompt = f"You are a helpful scheduling assistant. The current time is {current_time_str}. When extracting dates, convert relative time (like 'tomorrow at 3pm') to absolute ISO 8601 timestamps."

    try:
        response = client.chat.completions.create(
            model=settings.LLM_MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            tools=tools,
            tool_choice="auto" 
        )

        message = response.choices[0].message
        
        if message.tool_calls:
            for tool_call in message.tool_calls:
                if tool_call.function.name == "schedule_event":
                    arguments = json.loads(tool_call.function.arguments)
                    return arguments
        else:
            logger.warning("No tool calls found in LLM response.")
            return None

    except Exception as e:
        logger.error(f"Error calling LLM: {e}")
        return None
