from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from scheduler.models import AcademicSession, Cohort, Instructor, Room
from scheduler.roles import (
    ADMINISTRADOR_LOGISTICO, COORDINADOR_ACADEMICO, DISENADOR_CURRICULAR, DOCENTE, JEFE_DEPARTAMENTO,
    PROGRAMADOR_ACADEMICO, asignar_rol,
)


DEMO_USERNAME = "mayergomez"
DEMO_EMAIL = "mayergomez@agora.com"
DEMO_PASSWORD = "agora"

# Una cuenta por cada rol del Taller 1 (la de Mayer es el administrador académico).
# Usuario, correo, nombre, apellido y rol. Todas usan la contraseña de demostración.
CUENTAS_POR_ROL = [
    ("coordinador", "coordinador@agora.com", "Laura", "Méndez", COORDINADOR_ACADEMICO),
    ("disenador", "disenador@agora.com", "Diego", "Rincón", DISENADOR_CURRICULAR),
    ("jefe", "jefe@agora.com", "Patricia", "Vargas", JEFE_DEPARTAMENTO),
    ("logistico", "logistico@agora.com", "Andrés", "Castro", ADMINISTRADOR_LOGISTICO),
    ("programador", "programador@agora.com", "Valentina", "Rojas", PROGRAMADOR_ACADEMICO),
    ("docente", "docente@agora.com", "Ana", "Torres", DOCENTE),
]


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
        for username, email, first_name, last_name, rol in CUENTAS_POR_ROL:
            cuenta = User.objects.filter(email__iexact=email).first() or User(username=username)
            cuenta.username, cuenta.email = username, email
            cuenta.first_name, cuenta.last_name = first_name, last_name
            cuenta.is_superuser = False
            cuenta.set_password(DEMO_PASSWORD)
            cuenta.save()
            asignar_rol(cuenta, rol)
        # La cuenta del rol Docente queda vinculada con la docente Ana Torres, para que vea sus sesiones.
        docente = User.objects.get(username="docente")
        Instructor.objects.filter(user=docente).exclude(pk=instructors[0].pk).update(user=None)
        instructors[0].user = docente
        instructors[0].save(update_fields=["user"])

        self.stdout.write(self.style.SUCCESS("Datos listos. Cuentas de demostración (contraseña: agora):"))
        self.stdout.write(f"  {DEMO_EMAIL} : {DEMO_PASSWORD}  (Administrador académico)")
        for _, email, _, _, rol in CUENTAS_POR_ROL:
            self.stdout.write(f"  {email} : {DEMO_PASSWORD}  ({rol})")
