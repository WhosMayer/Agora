from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from scheduler.models import AcademicSession, Cohort, Instructor, Room


DEMO_USERNAME = "mayergomez"
DEMO_EMAIL = "mayergomez@agora.com"
DEMO_PASSWORD = "agora"


class Command(BaseCommand):
    help = "Crea datos de demostración y la cuenta de Ágora."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Elimina primero los datos académicos existentes.")

    def handle(self, *args, **options):
        if options["reset"]:
            AcademicSession.objects.all().delete()
            Cohort.objects.all().delete()
            Instructor.objects.all().delete()
            Room.objects.all().delete()

        User = get_user_model()
        user = (
            User.objects.filter(email__iexact=DEMO_EMAIL).first()
            or User.objects.filter(username="admin").first()
            or User(username=DEMO_USERNAME)
        )
        user.username = DEMO_USERNAME
        user.email = DEMO_EMAIL
        user.first_name, user.last_name = "Mayer", "Gómez"
        user.is_staff = True
        user.is_superuser = True
        # La cuenta de demostración se crea aquí y no pasa por las reglas del formulario de registro.
        user.set_password(DEMO_PASSWORD)
        user.save()

        cohorts = [
            Cohort.objects.get_or_create(code="2845001", defaults={"program": "Análisis y desarrollo de software"})[0],
            Cohort.objects.get_or_create(code="2845002", defaults={"program": "Gestión administrativa"})[0],
            Cohort.objects.get_or_create(code="2845003", defaults={"program": "Producción multimedia"})[0],
        ]
        instructors = [
            Instructor.objects.get_or_create(name="Ana Torres", defaults={"email": "ana@agora.local"})[0],
            Instructor.objects.get_or_create(name="Luis Pérez", defaults={"email": "luis@agora.local"})[0],
            Instructor.objects.get_or_create(name="Carolina Ruiz", defaults={"email": "carolina@agora.local"})[0],
        ]
        rooms = [
            Room.objects.get_or_create(code="A-101", defaults={"name": "Aula de software", "capacity": 30})[0],
            Room.objects.get_or_create(code="B-202", defaults={"name": "Laboratorio multimedia", "capacity": 24})[0],
            Room.objects.get_or_create(code="C-303", defaults={"name": "Aula multipropósito", "capacity": 36})[0],
        ]
        monday = date.today() - timedelta(days=date.today().weekday())
        demo = [
            (cohorts[0], "Programación Web", instructors[0], rooms[0], monday + timedelta(days=1), time(8), time(10)),
            (cohorts[2], "Producción audiovisual", instructors[2], rooms[1], monday + timedelta(days=2), time(14), time(16)),
            (cohorts[1], "Herramientas ofimáticas", instructors[1], rooms[2], monday + timedelta(days=3), time(10), time(12)),
        ]
        for cohort, title, instructor, room, day, start, end in demo:
            AcademicSession.objects.get_or_create(
                cohort=cohort, title=title, instructor=instructor, room=room, date=day, start_time=start,
                defaults={"end_time": end, "created_by": user},
            )
        self.stdout.write(self.style.SUCCESS(f"Datos listos. Correo: {DEMO_EMAIL} · Contraseña: {DEMO_PASSWORD}"))
