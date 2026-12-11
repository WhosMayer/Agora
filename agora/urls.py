from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from scheduler import cuentas

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", cuentas.acceso, name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("registro/", cuentas.registro, name="register"),
    path("recuperar/", cuentas.recuperar, name="password_reset"),
    path("recuperar/enviado/", cuentas.recuperar_enviado, name="password_reset_done"),
    path("restablecer/<uidb64>/<token>/", cuentas.restablecer, name="password_reset_confirm"),
    path("restablecer/listo/", cuentas.restablecer_listo, name="password_reset_complete"),
    path("perfil/", cuentas.perfil, name="profile"),
    path("usuarios/", cuentas.usuarios, name="users"),
    path("usuarios/<int:pk>/estado/", cuentas.usuario_estado, name="users_toggle"),
    path("usuarios/<int:pk>/eliminar/", cuentas.usuario_eliminar, name="users_delete"),
    path("", include("scheduler.urls")),
]
