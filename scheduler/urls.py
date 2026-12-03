from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("sesiones/", views.session_list, name="session_list"),
    path("sesiones/nueva/", views.session_create, name="session_create"),
    path("sesiones/<int:pk>/editar/", views.session_update, name="session_update"),
    path("sesiones/<int:pk>/eliminar/", views.session_delete, name="session_delete"),
    path("calendario/", views.calendar_view, name="calendar"),
    path("carga-horaria/", views.workload, name="workload"),
    path("carga-horaria/descargar/", views.workload_export, name="workload_export"),
]
