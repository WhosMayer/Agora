from django.apps import AppConfig


class SchedulerConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "scheduler"
    verbose_name = "Programación académica"

    def ready(self):
        from django.db.models.signals import post_migrate

        from .roles import crear_roles

        post_migrate.connect(crear_roles, sender=self)
