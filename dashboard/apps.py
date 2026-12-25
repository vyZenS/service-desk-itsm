from django.apps import AppConfig


class DashConfig(AppConfig):
    default_auto_config = 'django.db.models.BigAutoField'
    name = 'dashboard'
