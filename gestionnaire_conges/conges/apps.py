from django.apps import AppConfig


class CongesConfig(AppConfig):
    name = 'conges'

    def ready(self):
        from . import audit_signaux  # noqa: F401  (branche les récepteurs de signaux)
