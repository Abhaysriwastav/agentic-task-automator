from django.apps import AppConfig

class AutomatorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'automator'

    def ready(self):
        import automator.signals
