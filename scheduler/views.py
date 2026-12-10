import calendar
import csv
from collections import defaultdict
from datetime import date, datetime, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import AcademicSessionForm
from .models import AcademicSession, Instructor, Room


def monday_for(value):
    return value - timedelta(days=value.weekday())


def requested_week(request):
    raw = request.GET.get("week")
    if raw:
        try:
            return monday_for(datetime.strptime(raw, "%Y-%m-%d").date())
        except ValueError:
            pass
    return monday_for(date.today())


def visible_sessions(user):
    """Sesiones que el usuario puede ver: todas, o solo las suyas si es docente."""
    sessions = AcademicSession.objects.select_related("cohort", "instructor", "room")
    if user.has_perm("scheduler.ver_toda_programacion"):
        return sessions
    # El vínculo con el docente lo asigna el administrador académico; no se deduce del correo,
    # porque cualquiera podría registrarse con el correo de otra persona.
    return sessions.filter(instructor__user=user)


def sessions_for_week(monday, user=None):
    sessions = visible_sessions(user) if user else AcademicSession.objects.select_related("cohort", "instructor", "room")
    return sessions.filter(date__range=(monday, monday + timedelta(days=6)))


@login_required
def dashboard(request):
    monday = monday_for(date.today())
    weekly = list(sessions_for_week(monday, request.user).exclude(status=AcademicSession.Status.CANCELLED))
    upcoming = visible_sessions(request.user).filter(
        date__gte=date.today(), status=AcademicSession.Status.SCHEDULED
    )[:5]
    context = {
        "session_count": len(weekly),
        "teacher_count": len({item.instructor_id for item in weekly}),
        "room_count": len({item.room_id for item in weekly}),
        "upcoming": upcoming,
        "week_start": monday,
    }
    return render(request, "scheduler/dashboard.html", context)


@login_required
def session_list(request):
    sessions = visible_sessions(request.user)
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    if query:
        sessions = sessions.filter(
            Q(cohort__code__icontains=query)
            | Q(cohort__program__icontains=query)
            | Q(title__icontains=query)
            | Q(instructor__name__icontains=query)
            | Q(room__code__icontains=query)
        )
    if status in dict(AcademicSession.Status.choices):
        sessions = sessions.filter(status=status)
    return render(request, "scheduler/session_list.html", {"sessions": sessions, "query": query, "status": status})


@login_required
@permission_required("scheduler.add_academicsession", raise_exception=True)
def session_create(request):
    form = AcademicSessionForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        session = form.save(commit=False)
        session.created_by = request.user
        session.save()
        messages.success(request, "La sesión se programó correctamente.")
        return redirect("session_list")
    return render(request, "scheduler/session_form.html", {"form": form, "page_title": "Programar sesión", "submit_label": "Guardar sesión"})


@login_required
@permission_required("scheduler.change_academicsession", raise_exception=True)
def session_update(request, pk):
    session = get_object_or_404(AcademicSession, pk=pk)
    form = AcademicSessionForm(request.POST or None, instance=session)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La sesión se actualizó correctamente.")
        return redirect("session_list")
    return render(request, "scheduler/session_form.html", {"form": form, "page_title": "Editar sesión", "submit_label": "Guardar cambios", "session": session})


@login_required
@permission_required("scheduler.delete_academicsession", raise_exception=True)
def session_delete(request, pk):
    session = get_object_or_404(AcademicSession, pk=pk)
    if request.method == "POST":
        session.delete()
        messages.success(request, "La sesión se eliminó.")
        return redirect("session_list")
    return render(request, "scheduler/confirm_delete.html", {"session": session})


@login_required
def calendar_view(request):
    monday = requested_week(request)
    friday = monday + timedelta(days=4)
    sessions = sessions_for_week(monday, request.user)
    grouped = defaultdict(list)
    for item in sessions:
        grouped[item.date].append(item)
    days = []
    for offset in range(5):
        day = monday + timedelta(days=offset)
        days.append({"date": day, "label": calendar.day_name[day.weekday()], "sessions": grouped[day], "today": day == date.today()})
    context = {
        "days": days,
        "week_start": monday,
        "week_end": friday,
        "previous_week": (monday - timedelta(days=7)).isoformat(),
        "next_week": (monday + timedelta(days=7)).isoformat(),
        "current_week": monday_for(date.today()).isoformat(),
        "session_count": sessions.count(),
    }
    return render(request, "scheduler/calendar.html", context)


def workload_rows(monday):
    weekly = list(sessions_for_week(monday).filter(status=AcademicSession.Status.SCHEDULED))
    rows = []
    for instructor in Instructor.objects.filter(active=True):
        assigned = [item for item in weekly if item.instructor_id == instructor.id]
        hours = sum(item.duration_hours for item in assigned)
        occupancy = round(hours / instructor.max_weekly_hours * 100) if instructor.max_weekly_hours else 0
        rows.append({"instructor": instructor, "sessions": len(assigned), "hours": hours, "occupancy": min(occupancy, 100)})
    return rows


@login_required
@permission_required("scheduler.ver_carga_horaria", raise_exception=True)
def workload(request):
    monday = requested_week(request)
    rows = workload_rows(monday)
    total = sum(row["hours"] for row in rows)
    capacity = sum(row["instructor"].max_weekly_hours for row in rows)
    average = total / len(rows) if rows else 0
    occupancy = round(total / capacity * 100) if capacity else 0
    top = max(rows, key=lambda row: row["hours"], default=None)
    return render(request, "scheduler/workload.html", {
        "rows": rows,
        "total": total,
        "average": average,
        "occupancy": occupancy,
        "top": top,
        "week_start": monday,
        "previous_week": (monday - timedelta(days=7)).isoformat(),
        "next_week": (monday + timedelta(days=7)).isoformat(),
    })


@login_required
@permission_required("scheduler.ver_carga_horaria", raise_exception=True)
def workload_export(request):
    monday = requested_week(request)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="carga-horaria-{monday.isoformat()}.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(["Docente", "Sesiones", "Horas", "Ocupación"])
    for row in workload_rows(monday):
        writer.writerow([row["instructor"].name, row["sessions"], f'{row["hours"]:.1f}', f'{row["occupancy"]}%'])
    return response
