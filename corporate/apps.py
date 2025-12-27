from django.apps import AppConfig


class CoporateConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'corporate'
    def ready(self):
        import corporate.signals
