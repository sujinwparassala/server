from django.apps import AppConfig
import matrimony


class AccountsConfig(AppConfig):
    name = 'accounts'





class MatrimonyConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'matrimony'

    def ready(self):
        # This tells Django to look at your signals.py when the app starts
        import matrimony.signals