from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from .tasks import process_incoming_message
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
import logging

logger = logging.getLogger(__name__)

@method_decorator(csrf_exempt, name='dispatch')
class WebhookView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        Simple status check to verify the endpoint is up.
        """
        return Response({
            "status": "online", 
            "message": "Send a POST request with {'message': '...'} to schedule events."
        }, status=status.HTTP_200_OK)

    def post(self, request):
        """
        Receives a text payload and triggers the async task.
        Expected JSON: {"message": "Schedule a meeting..."}
        """
        logger.info(f"Webhook received data: {request.data}")
        
        message = request.data.get('message')   
        if not message:
            logger.error("No message provided in payload")
            return Response({"error": "No message provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Trigger Celery task
        task = process_incoming_message.delay(message)
        
        return Response({
            "status": "Processing initiated",
            "task_id": task.id
        }, status=status.HTTP_202_ACCEPTED)

from django.views.generic import TemplateView
from .models import Event

class DashboardView(TemplateView):
    template_name = "dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Get recent events, ordered by creation (newest first)
        context['events'] = Event.objects.all().order_by('-created_at')[:20]
        return context
