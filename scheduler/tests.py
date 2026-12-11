from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import AcademicSession, Cohort, Instructor, Room
from .roles import (
    ADMINISTRADOR_ACADEMICO, ADMINISTRADOR_LOGISTICO, COORDINADOR_ACADEMICO, DISENADOR_CURRICULAR, DOCENTE,
    JEFE_DEPARTAMENTO, PROGRAMADOR_ACADEMICO, ROLES, asignar_rol, rol_de,
)


class AgoraTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("tester", password="clave-segura")
        asignar_rol(self.user, PROGRAMADOR_ACADEMICO)
        self.cohort = Cohort.objects.create(code="1001", program="Desarrollo de software")
        self.other_cohort = Cohort.objects.create(code="1002", program="Multimedia")
        self.instructor = Instructor.objects.create(name="Ana Torres")
        self.other_instructor = Instructor.objects.create(name="Luis Pérez")
        self.room = Room.objects.create(code="A-101", name="Aula")
        self.other_room = Room.objects.create(code="B-202", name="Laboratorio")
        self.day = date.today() + timedelta(days=1)

    def make_session(self, **kwargs):
        data = {
            "cohort": self.cohort,
            "title": "Programación Web",
            "instructor": self.instructor,
            "room": self.room,
            "date": self.day,
            "start_time": time(8),
            "end_time": time(10),
        }
        data.update(kwargs)
        return AcademicSession.objects.create(**data)

    def test_login_required(self):
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(response, f'{reverse("login")}?next=/')

    def test_dashboard_for_authenticated_user(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)

    def test_rejects_end_before_start(self):
        session = AcademicSession(
            cohort=self.cohort, title="Prueba", instructor=self.instructor, room=self.room,
            date=self.day, start_time=time(10), end_time=time(9),
        )
        with self.assertRaises(ValidationError):
            session.full_clean()

    def test_rejects_instructor_overlap(self):
        self.make_session()
        conflicting = AcademicSession(
            cohort=self.other_cohort, title="Cruce", instructor=self.instructor, room=self.other_room,
            date=self.day, start_time=time(9), end_time=time(11),
        )
        with self.assertRaises(ValidationError):
            conflicting.full_clean()

    def test_allows_separate_resources(self):
        self.make_session()
        second = AcademicSession.objects.create(
            cohort=self.other_cohort, title="Sin cruce", instructor=self.other_instructor, room=self.other_room,
            date=self.day, start_time=time(9), end_time=time(11),
        )
        self.assertIsNotNone(second.pk)

    def test_create_session(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("session_create"), {
            "cohort": self.cohort.pk, "title": "Bases de Datos", "instructor": self.instructor.pk,
            "room": self.room.pk, "date": self.day.isoformat(), "start_time": "08:00",
            "end_time": "10:00", "status": "scheduled", "notes": "",
        })
        self.assertRedirects(response, reverse("session_list"))
        self.assertEqual(AcademicSession.objects.count(), 1)

    def test_edit_form_prefills_date_and_time(self):
        self.client.force_login(self.user)
        session = self.make_session()
        response = self.client.get(reverse("session_update", args=[session.pk]))
        self.assertContains(response, f'value="{self.day.isoformat()}"')
        self.assertContains(response, 'value="08:00"')

    def test_calendar_and_workload_render(self):
        self.client.force_login(self.user)
        self.make_session()
        self.assertEqual(self.client.get(reverse("calendar")).status_code, 200)
        self.assertEqual(self.client.get(reverse("workload")).status_code, 200)

    def test_csv_export(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("workload_export"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])


class CuentasTests(TestCase):
    def setUp(self):
        from django.core.cache import cache
        cache.clear()
        self.user = get_user_model().objects.create_user(
            "laura", email="laura@agora.local", password="Clave-Segura-2026", first_name="Laura", last_name="Martínez"
        )

    def registro(self, **cambios):
        datos = {
            "first_name": "Andrés", "last_name": "Rojas", "email": "andres@agora.local", "username": "arojas",
            "password1": "Horario-Seguro-77", "password2": "Horario-Seguro-77",
        }
        datos.update(cambios)
        return self.client.post(reverse("register"), datos)

    def test_registro_crea_cuenta_e_inicia_sesion(self):
        response = self.registro()
        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(get_user_model().objects.filter(username="arojas", email="andres@agora.local").exists())
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)

    def test_registro_rechaza_correo_repetido_y_contrasenas_debiles(self):
        self.assertContains(self.registro(email="LAURA@agora.local"), "Ya existe una cuenta con este correo")
        self.assertContains(self.registro(password1="12345678", password2="12345678"), "field-error")
        self.assertContains(self.registro(password2="Otra-Clave-99"), "field-error")
        self.assertFalse(get_user_model().objects.filter(username="arojas").exists())

    def test_inicio_con_usuario_o_correo(self):
        for identificador in ("laura", "Laura@Agora.local"):
            response = self.client.post(reverse("login"), {"username": identificador, "password": "Clave-Segura-2026"})
            self.assertRedirects(response, reverse("dashboard"))
            self.client.post(reverse("logout"))
        response = self.client.post(reverse("login"), {"username": "laura", "password": "incorrecta"})
        self.assertContains(response, "Usuario, correo o contraseña incorrectos.")

    def test_limite_de_seis_intentos_por_minuto(self):
        for _ in range(6):
            self.assertEqual(self.client.post(reverse("login"), {"username": "laura", "password": "x"}).status_code, 200)
        self.assertEqual(self.client.post(reverse("login"), {"username": "laura", "password": "x"}).status_code, 429)

    def test_recuperacion_de_contrasena(self):
        from django.core import mail
        response = self.client.post(reverse("password_reset"), {"email": "laura@agora.local"})
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        enlace = next(linea for linea in mail.outbox[0].body.splitlines() if "/restablecer/" in linea)
        ruta = enlace.split("testserver", 1)[1]
        formulario = self.client.get(ruta, follow=True)
        self.assertContains(formulario, "Nueva contraseña")
        response = self.client.post(formulario.redirect_chain[-1][0], {"new_password1": "Nueva-Clave-2026", "new_password2": "Nueva-Clave-2026"})
        self.assertRedirects(response, reverse("password_reset_complete"))
        self.assertTrue(self.client.login(username="laura", password="Nueva-Clave-2026"))

    def test_recuperacion_responde_igual_si_el_correo_no_existe(self):
        from django.core import mail
        response = self.client.post(reverse("password_reset"), {"email": "nadie@agora.local"})
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)

    def test_perfil_actualiza_datos_y_contrasena(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("profile"), {"accion": "datos", "datos-first_name": "Laura", "datos-last_name": "Gómez", "datos-email": "laura.g@agora.local"})
        self.assertRedirects(response, reverse("profile"))
        self.user.refresh_from_db()
        self.assertEqual((self.user.last_name, self.user.email), ("Gómez", "laura.g@agora.local"))
        response = self.client.post(reverse("profile"), {"accion": "contrasena", "clave-old_password": "mala", "clave-new_password1": "Otra-Clave-2026", "clave-new_password2": "Otra-Clave-2026"})
        self.assertEqual(response.status_code, 200)
        response = self.client.post(reverse("profile"), {"accion": "contrasena", "clave-old_password": "Clave-Segura-2026", "clave-new_password1": "Otra-Clave-2026", "clave-new_password2": "Otra-Clave-2026"})
        self.assertRedirects(response, reverse("profile"))
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)

    def test_cerrar_sesion_exige_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        self.client.post(reverse("logout"))
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)


class RolesTests(TestCase):
    def setUp(self):
        from django.core.cache import cache
        cache.clear()
        self.cohort = Cohort.objects.create(code="1001", program="Desarrollo de software")
        self.room = Room.objects.create(code="A-101", name="Aula")
        self.ana = Instructor.objects.create(name="Ana Torres", email="ana@agora.local")
        self.luis = Instructor.objects.create(name="Luis Pérez", email="luis@agora.local")
        # Un día hábil futuro: el calendario muestra de lunes a viernes.
        day = date.today() + timedelta(days=1)
        while day.weekday() >= 5:
            day += timedelta(days=1)
        self.dia = day
        AcademicSession.objects.create(cohort=self.cohort, title="Clase de Ana", instructor=self.ana, room=self.room, date=day, start_time=time(8), end_time=time(10))
        AcademicSession.objects.create(cohort=self.cohort, title="Clase de Luis", instructor=self.luis, room=self.room, date=day, start_time=time(10), end_time=time(12))

    def cuenta(self, username, rol=None, **datos):
        user = get_user_model().objects.create_user(username, password="Clave-Segura-2026", **datos)
        if rol:
            asignar_rol(user, rol)
        return user

    def test_existen_los_siete_roles_del_taller(self):
        from django.contrib.auth.models import Group
        self.assertEqual(set(Group.objects.values_list("name", flat=True)), set(ROLES))
        self.assertEqual(len(ROLES), 7)

    def test_cuenta_nueva_empieza_como_docente(self):
        self.client.post(reverse("register"), {
            "first_name": "Ana", "last_name": "Torres", "email": "ana@agora.local", "username": "atorres",
            "password1": "Horario-Seguro-77", "password2": "Horario-Seguro-77",
        })
        user = get_user_model().objects.get(username="atorres")
        self.assertEqual(rol_de(user), DOCENTE)
        self.assertFalse(user.is_staff)
        # Aunque use el correo de Ana, no ve sus sesiones hasta que el administrador lo vincule.
        response = self.client.get(reverse("session_list"))
        self.assertNotContains(response, "Clase de Ana")
        self.assertEqual(self.client.get(reverse("session_create")).status_code, 403)

    def test_docente_vinculado_solo_ve_sus_sesiones(self):
        user = self.cuenta("ana", DOCENTE)
        self.ana.user = user
        self.ana.save()
        self.client.force_login(user)
        for nombre in ("session_list", "calendar", "dashboard"):
            ruta = reverse(nombre) + (f"?week={self.dia.isoformat()}" if nombre == "calendar" else "")
            response = self.client.get(ruta)
            self.assertContains(response, "Clase de Ana", msg_prefix=nombre)
            self.assertNotContains(response, "Clase de Luis", msg_prefix=nombre)
        self.assertNotContains(self.client.get(reverse("dashboard")), reverse("session_create"))

    def test_permisos_de_cada_rol(self):
        sesion = AcademicSession.objects.first()
        rutas = {
            "programar": reverse("session_create"),
            "editar": reverse("session_update", args=[sesion.pk]),
            "carga": reverse("workload"),
            "csv": reverse("workload_export"),
            "usuarios": reverse("users"),
        }
        esperado = {
            ADMINISTRADOR_ACADEMICO: {"programar", "editar", "carga", "csv", "usuarios"},
            COORDINADOR_ACADEMICO: {"programar", "editar", "carga", "csv"},
            PROGRAMADOR_ACADEMICO: {"programar", "editar", "carga", "csv"},
            JEFE_DEPARTAMENTO: {"carga", "csv"},
            DISENADOR_CURRICULAR: set(),
            ADMINISTRADOR_LOGISTICO: set(),
            DOCENTE: set(),
        }
        for rol, permitidas in esperado.items():
            self.client.force_login(self.cuenta(f"u{ROLES.index(rol)}", rol))
            for nombre, ruta in rutas.items():
                codigo = self.client.get(ruta).status_code
                self.assertEqual(codigo, 200 if nombre in permitidas else 403, f"{rol} → {nombre}")
            todas = self.client.get(reverse("session_list"))
            if rol != DOCENTE:
                self.assertContains(todas, "Clase de Luis", msg_prefix=rol)

    def test_panel_de_administracion_segun_rol(self):
        con_panel = {ADMINISTRADOR_ACADEMICO, COORDINADOR_ACADEMICO, DISENADOR_CURRICULAR, ADMINISTRADOR_LOGISTICO}
        for rol in ROLES:
            user = self.cuenta(f"p{ROLES.index(rol)}", rol)
            self.assertEqual(user.is_staff, rol in con_panel, rol)
        disenador = get_user_model().objects.get(username=f"p{ROLES.index(DISENADOR_CURRICULAR)}")
        self.assertTrue(disenador.has_perm("scheduler.change_cohort"))
        self.assertFalse(disenador.has_perm("scheduler.change_room"))

    def test_administrador_academico_asigna_roles_y_vincula_docentes(self):
        admin = self.cuenta("admin2", ADMINISTRADOR_ACADEMICO)
        otra = self.cuenta("nueva", DOCENTE)
        self.client.force_login(admin)
        response = self.client.post(reverse("users"), {"usuario": otra.pk, "rol": DOCENTE, "docente": self.luis.pk})
        self.assertRedirects(response, reverse("users"))
        self.luis.refresh_from_db()
        self.assertEqual(self.luis.user, otra)
        self.client.post(reverse("users"), {"usuario": otra.pk, "rol": PROGRAMADOR_ACADEMICO})
        otra.refresh_from_db()
        self.assertEqual(rol_de(otra), PROGRAMADOR_ACADEMICO)
        self.luis.refresh_from_db()
        self.assertIsNone(self.luis.user)
        # No puede cambiar su propio rol ni darse permisos de superusuario desde el panel.
        self.client.post(reverse("users"), {"usuario": admin.pk, "rol": DOCENTE})
        self.assertEqual(rol_de(admin), ADMINISTRADOR_ACADEMICO)
        self.assertFalse(admin.has_perm("auth.change_user"))

    def test_un_docente_no_se_vincula_a_dos_cuentas(self):
        admin = self.cuenta("admin3", ADMINISTRADOR_ACADEMICO)
        primera, segunda = self.cuenta("c1", DOCENTE), self.cuenta("c2", DOCENTE)
        self.ana.user = primera
        self.ana.save()
        self.client.force_login(admin)
        response = self.client.post(reverse("users"), {"usuario": segunda.pk, "rol": DOCENTE, "docente": self.ana.pk}, follow=True)
        self.assertContains(response, "ya está vinculado a otra cuenta")
        self.ana.refresh_from_db()
        self.assertEqual(self.ana.user, primera)


class DemoTests(TestCase):
    def test_seed_demo_crea_una_cuenta_por_rol(self):
        from django.core.management import call_command
        from io import StringIO
        call_command("seed_demo", stdout=StringIO())
        call_command("seed_demo", stdout=StringIO())  # se puede ejecutar dos veces sin duplicar
        User = get_user_model()
        self.assertEqual(User.objects.count(), 7)
        roles = {rol_de(user) for user in User.objects.all()}
        self.assertEqual(roles, set(ROLES))
        docente = User.objects.get(email="docente@agora.com")
        self.assertEqual(docente.docente.name, "Ana Torres")
        self.assertTrue(self.client.login(username="docente@agora.com", password="agora"))
        response = self.client.get(reverse("session_list"))
        self.assertContains(response, "Programación Web")
        self.assertNotContains(response, "Herramientas ofimáticas")


class CuentasAdministradasTests(TestCase):
    def setUp(self):
        from django.core.cache import cache
        cache.clear()
        User = get_user_model()
        self.admin = User.objects.create_user("admin4", password="Clave-Segura-2026")
        asignar_rol(self.admin, ADMINISTRADOR_ACADEMICO)
        self.otra = User.objects.create_user("felipe", email="felipe@agora.local", password="Clave-Segura-2026", first_name="Felipe")
        asignar_rol(self.otra, PROGRAMADOR_ACADEMICO)
        self.client.force_login(self.admin)

    def test_desactivar_y_activar_cuenta(self):
        self.client.post(reverse("users_toggle", args=[self.otra.pk]))
        self.otra.refresh_from_db()
        self.assertFalse(self.otra.is_active)
        # Una cuenta desactivada no inicia sesión y recibe un mensaje claro.
        self.client.logout()
        response = self.client.post(reverse("login"), {"username": "felipe@agora.local", "password": "Clave-Segura-2026"})
        self.assertContains(response, "Esta cuenta está desactivada")
        # Con una contraseña incorrecta no se revela que la cuenta existe.
        response = self.client.post(reverse("login"), {"username": "felipe", "password": "otra-clave"})
        self.assertContains(response, "Usuario, correo o contraseña incorrectos")
        self.client.force_login(self.admin)
        self.client.post(reverse("users_toggle", args=[self.otra.pk]))
        self.otra.refresh_from_db()
        self.assertTrue(self.otra.is_active)

    def test_desactivar_cierra_la_sesion_abierta(self):
        from django.test import Client
        sesion_de_felipe = Client()
        sesion_de_felipe.force_login(self.otra)
        self.assertEqual(sesion_de_felipe.get(reverse("dashboard")).status_code, 200)
        self.client.post(reverse("users_toggle", args=[self.otra.pk]))
        self.assertRedirects(sesion_de_felipe.get(reverse("dashboard")), f"{reverse('login')}?next=/", fetch_redirect_response=False)

    def test_eliminar_cuenta_pide_confirmacion_y_conserva_sesiones(self):
        cohort = Cohort.objects.create(code="1001", program="Software")
        room = Room.objects.create(code="A-1", name="Aula")
        docente = Instructor.objects.create(name="Felipe Torres", user=self.otra)
        sesion = AcademicSession.objects.create(
            cohort=cohort, title="Clase", instructor=docente, room=room, date=date.today(),
            start_time=time(8), end_time=time(10), created_by=self.otra,
        )
        response = self.client.get(reverse("users_delete", args=[self.otra.pk]))
        self.assertContains(response, "Eliminar definitivamente")
        self.assertTrue(get_user_model().objects.filter(pk=self.otra.pk).exists())
        self.assertRedirects(self.client.post(reverse("users_delete", args=[self.otra.pk])), reverse("users"))
        self.assertFalse(get_user_model().objects.filter(pk=self.otra.pk).exists())
        sesion.refresh_from_db()
        docente.refresh_from_db()
        self.assertIsNone(sesion.created_by)
        self.assertIsNone(docente.user)

    def test_no_se_puede_desactivar_ni_eliminar_la_propia_cuenta_ni_un_superusuario(self):
        jefe = get_user_model().objects.create_superuser("root2", password="Clave-Segura-2026")
        for cuenta in (self.admin, jefe):
            self.client.post(reverse("users_toggle", args=[cuenta.pk]))
            self.client.post(reverse("users_delete", args=[cuenta.pk]))
            cuenta.refresh_from_db()
            self.assertTrue(cuenta.is_active)

    def test_otros_roles_no_administran_cuentas(self):
        for rol in ROLES:
            if rol == ADMINISTRADOR_ACADEMICO:
                continue
            usuario = get_user_model().objects.create_user(f"r{ROLES.index(rol)}", password="Clave-Segura-2026")
            asignar_rol(usuario, rol)
            self.client.force_login(usuario)
            self.assertEqual(self.client.post(reverse("users_toggle", args=[self.otra.pk])).status_code, 403, rol)
            self.assertEqual(self.client.post(reverse("users_delete", args=[self.otra.pk])).status_code, 403, rol)
        self.otra.refresh_from_db()
        self.assertTrue(self.otra.is_active)
