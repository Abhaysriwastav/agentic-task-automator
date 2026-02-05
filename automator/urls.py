from django.urls import path
from .views import WebhookView, DashboardView

urlpatterns = [
    path('webhook/', WebhookView.as_view(), name='webhook'),
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
]
