# App config for the accounts module
import os

from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        # Start the background scheduler, but skip it in the dev auto-reloader process
        # Django runs this hook twice in development (main + auto-reloader child).
        # We only want one scheduler thread, so guard it with RUN_MAIN.
        if os.environ.get('RUN_MAIN') or not os.environ.get('DJANGO_AUTORELOAD'):
            from . import scheduler
            scheduler.start()
