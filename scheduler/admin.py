from django.contrib import admin

from .models import AcademicSession, Cohort, Instructor, Room


@admin.register(AcademicSession)
class AcademicSessionAdmin(admin.ModelAdmin):
    list_display = ("date", "start_time", "end_time", "cohort", "title", "instructor", "room", "status")
    list_filter = ("status", "date", "instructor", "room")
    search_fields = ("cohort__code", "cohort__program", "title", "instructor__name", "room__code")
    date_hierarchy = "date"


admin.site.register(Cohort)
admin.site.register(Instructor)
admin.site.register(Room)
