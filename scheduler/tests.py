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
