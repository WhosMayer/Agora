from django import forms

from .models import AcademicSession, Cohort, Instructor, Room


class AcademicSessionForm(forms.ModelForm):
    class Meta:
        model = AcademicSession
        fields = ["cohort", "title", "instructor", "room", "date", "start_time", "end_time", "status", "notes"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "start_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "end_time": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }
        help_texts = {
            "cohort": "Grupo que recibirá la sesión.",
            "end_time": "Debe ser posterior a la hora de inicio.",
            "notes": "Opcional.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["cohort"].queryset = Cohort.objects.filter(active=True)
        self.fields["instructor"].queryset = Instructor.objects.filter(active=True)
        self.fields["room"].queryset = Room.objects.filter(active=True)
        self.fields["title"].widget.attrs.update({"placeholder": "Ej. Programación Web"})
