from django.apps import AppConfig


class M2MarocConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'M2Maroc'
# monapp/apps.py

def ready(self):
        import M2Maroc.signals
