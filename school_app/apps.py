from django.apps import AppConfig

class SchoolAppConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'school_app'
    verbose_name = 'School Management'

    def ready(self):
        # Import signals only after the app is ready
        # This prevents model registration issues during app loading
        from django.conf import settings
        
        # Only import models after all apps are loaded
        if not settings.configured:
            return
            
        try:
            import school_app.signals  # noqa F401
        except ImportError:
            # Skip if signals.py doesn't exist or can't be imported
            pass