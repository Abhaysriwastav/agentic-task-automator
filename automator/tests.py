from django.test import TestCase
from unittest.mock import patch, MagicMock
from django.utils import timezone
from datetime import timedelta
from .models import Event
from .services import check_conflicts, parse_intent
from .tasks import process_incoming_message

class AutomatorTests(TestCase):
    def setUp(self):
        self.start_time = timezone.now()
        self.end_time = self.start_time + timedelta(hours=1)
        self.event = Event.objects.create(
            summary="Existing Meeting",
            start_time=self.start_time,
            end_time=self.end_time
        )

    def test_conflict_detection(self):
        # Overlapping time
        conflicts = check_conflicts(self.start_time, self.end_time)
        self.assertTrue(conflicts.exists())
        
        # Non-overlapping time
        future_start = self.end_time + timedelta(hours=1)
        future_end = future_start + timedelta(hours=1)
        conflicts = check_conflicts(future_start, future_end)
        self.assertFalse(conflicts.exists())

    @patch('automator.services.get_llm_client')
    def test_llm_parsing(self, mock_get_client):
        # Mock LLM response
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_message = MagicMock()
        mock_tool_call = MagicMock()
        
        mock_tool_call.function.name = "schedule_event"
        mock_tool_call.function.arguments = '{"summary": "Test Event", "start_time": "2023-10-27T10:00:00", "end_time": "2023-10-27T11:00:00"}'
        
        mock_message.tool_calls = [mock_tool_call]
        mock_response.choices = [MagicMock(message=mock_message)]
        mock_client.chat.completions.create.return_value = mock_response
        mock_get_client.return_value = mock_client

        result = parse_intent("Schedule a Test Event")
        self.assertEqual(result['summary'], "Test Event")

    @patch('automator.tasks.parse_intent')
    def test_process_message_task(self, mock_parse):
        # Test successful scheduling
        future_start = timezone.now() + timedelta(days=1)
        future_end = future_start + timedelta(hours=1)
        
        mock_parse.return_value = {
            "summary": "Future Event",
            "start_time": future_start,
            "end_time": future_end,
            "description": "test"
        }
        
        result = process_incoming_message("Schedule Future Event")
        self.assertIn("Event created", result)
        self.assertEqual(Event.objects.count(), 2)
