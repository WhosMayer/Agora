from django.contrib import admin

from .models import AcademicSession, Cohort, Instructor, Room


@admin.register(AcademicSession)
class AcademicSessionAdmin(admin.ModelAdmin):
    list_display = ("date", "start_time", "end_time", "cohort", "title", "instructor", "room", "status")
    list_filter = ("status", "date", "instructor", "room")
    search_fields = ("cohort__code", "cohort__program", "title", "instructor__name", "room__code")
    date_hierarchy = "date"


@admin.register(Instructor)
class InstructorAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "max_weekly_hours", "active", "user")
    list_filter = ("active",)
    search_fields = ("name", "email")

    def get_readonly_fields(self, request, obj=None):
        # Solo quien asigna roles puede vincular un docente con una cuenta.
        return () if request.user.has_perm("scheduler.gestionar_roles") else ("user",)


admin.site.register(Cohort)
admin.site.register(Room)
