from datetime import date, time, timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import AcademicSession, Cohort, Instructor, Room


class AgoraTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("tester", password="clave-segura")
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
