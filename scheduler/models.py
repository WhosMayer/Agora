from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class Cohort(models.Model):
    code = models.CharField("ficha", max_length=20, unique=True)
    program = models.CharField("programa", max_length=160)
    active = models.BooleanField("activa", default=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "ficha"
        verbose_name_plural = "fichas"

    def __str__(self):
        return f"{self.code} · {self.program}"


class Instructor(models.Model):
    name = models.CharField("nombre", max_length=120)
    email = models.EmailField("correo", blank=True)
    max_weekly_hours = models.PositiveSmallIntegerField("máximo de horas semanales", default=20)
    active = models.BooleanField("activo", default=True)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="docente", verbose_name="cuenta de usuario",
        help_text="Cuenta con la que este docente consulta sus sesiones. La asigna el administrador académico.",
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "docente"
        verbose_name_plural = "docentes"

    def __str__(self):
        return self.name


class Room(models.Model):
    code = models.CharField("código", max_length=20, unique=True)
    name = models.CharField("nombre", max_length=100)
    capacity = models.PositiveSmallIntegerField("capacidad", default=30)
    active = models.BooleanField("activo", default=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "ambiente"
        verbose_name_plural = "ambientes"

    def __str__(self):
        return f"{self.code} · {self.name}"


class AcademicSession(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Programada"
        CANCELLED = "cancelled", "Cancelada"

    cohort = models.ForeignKey(Cohort, on_delete=models.PROTECT, related_name="sessions", verbose_name="ficha")
    title = models.CharField("actividad", max_length=140)
    instructor = models.ForeignKey(Instructor, on_delete=models.PROTECT, related_name="sessions", verbose_name="docente")
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="sessions", verbose_name="ambiente")
    date = models.DateField("fecha")
    start_time = models.TimeField("hora de inicio")
    end_time = models.TimeField("hora de finalización")
    status = models.CharField("estado", max_length=12, choices=Status.choices, default=Status.SCHEDULED)
    notes = models.TextField("observaciones", blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="academic_sessions")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "start_time"]
        verbose_name = "sesión académica"
        verbose_name_plural = "sesiones académicas"
        indexes = [models.Index(fields=["date", "start_time"])]
        permissions = [
            ("ver_toda_programacion", "Puede ver la programación de todos los docentes"),
            ("ver_carga_horaria", "Puede ver y exportar la carga horaria"),
            ("gestionar_roles", "Puede asignar roles a los usuarios"),
        ]

    def __str__(self):
        return f"{self.cohort.code} · {self.title} · {self.date} {self.start_time:%H:%M}"

    @property
    def duration_hours(self):
        start = timedelta(hours=self.start_time.hour, minutes=self.start_time.minute)
        end = timedelta(hours=self.end_time.hour, minutes=self.end_time.minute)
        return (end - start).total_seconds() / 3600

    def clean(self):
        errors = {}
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            errors["end_time"] = "La hora final debe ser posterior a la hora de inicio."
        if self.date and self.start_time and self.end_time and self.status != self.Status.CANCELLED:
            overlaps = AcademicSession.objects.filter(
                date=self.date,
                start_time__lt=self.end_time,
                end_time__gt=self.start_time,
            ).exclude(pk=self.pk).exclude(status=self.Status.CANCELLED)
            conflict = overlaps.filter(Q(cohort=self.cohort) | Q(instructor=self.instructor) | Q(room=self.room)).first()
            if conflict:
                resources = []
                if conflict.cohort_id == self.cohort_id:
                    resources.append("la ficha")
                if conflict.instructor_id == self.instructor_id:
                    resources.append("el docente")
                if conflict.room_id == self.room_id:
                    resources.append("el ambiente")
                errors["start_time"] = (
                    f"Existe un cruce con {', '.join(resources)} entre "
                    f"{conflict.start_time:%H:%M} y {conflict.end_time:%H:%M}."
                )
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
