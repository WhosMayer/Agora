"""Cuentas de usuario: registro, inicio de sesión, recuperación de contraseña y perfil."""
from functools import wraps

from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model, login, update_session_auth_hash
from django.contrib.auth import views as auth_views
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, SetPasswordForm, UserCreationForm
from django.core.cache import cache
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.debug import sensitive_post_parameters

from .models import Instructor
from .roles import DESCRIPCIONES, DOCENTE, ROLES, asignar_rol, rol_de

User = get_user_model()

MAX_INTENTOS = 6
VENTANA_SEGUNDOS = 60
AYUDA_CONTRASENA = "Mínimo 8 caracteres. No uses solo números, una contraseña común ni tus datos personales."


# ---------- Límite de intentos ----------

def limitar_intentos(alcance):
    """Permite como máximo MAX_INTENTOS envíos por minuto desde una misma dirección IP."""
    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if request.method == "POST":
                clave = f"agora:intentos:{alcance}:{request.META.get('REMOTE_ADDR', 'desconocida')}"
                if cache.add(clave, 1, VENTANA_SEGUNDOS):
                    intentos = 1
                else:
                    try:
                        intentos = cache.incr(clave)
                    except ValueError:
                        cache.set(clave, 1, VENTANA_SEGUNDOS)
                        intentos = 1
                if intentos > MAX_INTENTOS:
                    return render(request, "registration/demasiados_intentos.html", status=429)
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador


# ---------- Autenticación con usuario o correo ----------

class UsuarioOCorreoBackend(ModelBackend):
    """Permite iniciar sesión con el nombre de usuario o con el correo de la cuenta."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username and "@" in username:
            user = User.objects.filter(email__iexact=username.strip()).order_by("pk").first()
            if user is None:
                User().set_password(password)  # mismo tiempo de respuesta exista o no la cuenta
                return None
            if user.check_password(password) and self.user_can_authenticate(user):
                return user
            return None
        return super().authenticate(request, username=username, password=password, **kwargs)


# ---------- Formularios ----------

class AccesoForm(AuthenticationForm):
    error_messages = {
        "invalid_login": "Usuario, correo o contraseña incorrectos.",
        "inactive": "Esta cuenta está desactivada. Comunícate con el administrador.",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Usuario o correo"
        self.fields["username"].widget.attrs.update({"autocomplete": "username", "placeholder": "Ej. admin o tu correo"})
        self.fields["password"].label = "Contraseña"

    def clean(self):
        try:
            return super().clean()
        except forms.ValidationError:
            # Si los datos son correctos pero la cuenta está desactivada, se dice claramente.
            identificador = (self.cleaned_data.get("username") or "").strip()
            clave = self.cleaned_data.get("password")
            campo = "email__iexact" if "@" in identificador else "username__iexact"
            cuenta = User.objects.filter(**{campo: identificador}).order_by("pk").first() if identificador else None
            if cuenta is not None and not cuenta.is_active and clave and cuenta.check_password(clave):
                raise forms.ValidationError(self.error_messages["inactive"], code="inactive")
            raise


class RegistroForm(UserCreationForm):
    first_name = forms.CharField(label="Nombre", max_length=80)
    last_name = forms.CharField(label="Apellido", max_length=80)
    email = forms.EmailField(label="Correo", max_length=254)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "email", "username")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        ejemplos = {
            "first_name": ("given-name", "Ej. Laura"),
            "last_name": ("family-name", "Ej. Martínez"),
            "email": ("email", "Ej. laura@institucion.edu.co"),
            "username": ("username", "Ej. lmartinez"),
        }
        for nombre, (autocompletar, ejemplo) in ejemplos.items():
            self.fields[nombre].widget.attrs.update({"autocomplete": autocompletar, "placeholder": ejemplo})
        self.fields["username"].label = "Usuario"
        self.fields["username"].help_text = "Letras, números y . _ - (sin espacios ni @)."
        self.fields["password1"].label = "Contraseña"
        self.fields["password1"].help_text = AYUDA_CONTRASENA
        self.fields["password2"].label = "Confirmar contraseña"
        self.fields["password2"].help_text = ""
        for nombre in ("password1", "password2"):
            self.fields[nombre].widget.attrs["autocomplete"] = "new-password"

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Ya existe una cuenta con este correo. Inicia sesión o recupera tu contraseña.")
        return email

    def clean_username(self):
        username = super().clean_username()
        if "@" in username:
            raise forms.ValidationError("El usuario no puede contener @.")
        return username


class PerfilForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")
        labels = {"first_name": "Nombre", "last_name": "Apellido", "email": "Correo"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nombre in self.fields:
            self.fields[nombre].required = True

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Ese correo ya pertenece a otra cuenta.")
        return email


class CambioContrasenaForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].label = "Contraseña actual"
        self.fields["new_password1"].label = "Nueva contraseña"
        self.fields["new_password1"].help_text = AYUDA_CONTRASENA
        self.fields["new_password2"].label = "Confirmar nueva contraseña"


class NuevaContrasenaForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["new_password1"].label = "Nueva contraseña"
        self.fields["new_password1"].help_text = AYUDA_CONTRASENA
        self.fields["new_password2"].label = "Confirmar nueva contraseña"


# ---------- Vistas ----------

acceso = limitar_intentos("acceso")(auth_views.LoginView.as_view(
    template_name="registration/login.html",
    authentication_form=AccesoForm,
    redirect_authenticated_user=True,
))


@sensitive_post_parameters("password1", "password2")
@limitar_intentos("registro")
def registro(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegistroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        # Toda cuenta nueva empieza con el rol de menor acceso; el administrador académico la ajusta.
        asignar_rol(user, DOCENTE)
        login(request, user, backend="scheduler.cuentas.UsuarioOCorreoBackend")
        messages.success(
            request,
            f"Tu cuenta está lista, {user.first_name}. Empieza con el rol Docente; "
            "un administrador académico puede cambiarlo o vincularte con tu perfil de docente.",
        )
        return redirect("dashboard")
    return render(request, "registration/registro.html", {"form": form})


recuperar = limitar_intentos("recuperar")(auth_views.PasswordResetView.as_view(
    template_name="registration/recuperar.html",
    email_template_name="registration/correo_recuperacion.txt",
    subject_template_name="registration/correo_recuperacion_asunto.txt",
    success_url=reverse_lazy("password_reset_done"),
))
recuperar_enviado = auth_views.PasswordResetDoneView.as_view(template_name="registration/recuperar_enviado.html")
restablecer = limitar_intentos("restablecer")(auth_views.PasswordResetConfirmView.as_view(
    template_name="registration/restablecer.html",
    form_class=NuevaContrasenaForm,
    success_url=reverse_lazy("password_reset_complete"),
))
restablecer_listo = auth_views.PasswordResetCompleteView.as_view(template_name="registration/restablecer_listo.html")


@login_required
@sensitive_post_parameters("old_password", "new_password1", "new_password2")
def perfil(request):
    accion = request.POST.get("accion") if request.method == "POST" else None
    datos_form = PerfilForm(request.POST if accion == "datos" else None, instance=request.user, prefix="datos")
    clave_form = CambioContrasenaForm(request.user, request.POST if accion == "contrasena" else None, prefix="clave")
    if accion == "datos" and datos_form.is_valid():
        datos_form.save()
        messages.success(request, "Tus datos se actualizaron.")
        return redirect("profile")
    if accion == "contrasena" and clave_form.is_valid():
        user = clave_form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Tu contraseña se actualizó.")
        return redirect("profile")
    docente = Instructor.objects.filter(user=request.user).first()
    return render(request, "scheduler/perfil.html", {"datos_form": datos_form, "clave_form": clave_form, "docente": docente})


@login_required
@permission_required("scheduler.gestionar_roles", raise_exception=True)
def usuarios(request):
    """Lista las cuentas y permite al administrador académico asignar roles y vincular docentes."""
    User = get_user_model()
    if request.method == "POST":
        usuario = get_object_or_404(User, pk=request.POST.get("usuario"))
        rol = request.POST.get("rol")
        docente_id = request.POST.get("docente") or None
        docente = get_object_or_404(Instructor, pk=docente_id) if docente_id else None
        if usuario == request.user or usuario.is_superuser:
            messages.error(request, "No puedes cambiar el rol de tu propia cuenta ni el de un superusuario.")
        elif rol not in ROLES:
            messages.error(request, "Elige un rol válido.")
        elif docente and docente.user_id not in (None, usuario.pk):
            messages.error(request, f"{docente.name} ya está vinculado a otra cuenta.")
        else:
            with transaction.atomic():
                asignar_rol(usuario, rol)
                Instructor.objects.filter(user=usuario).update(user=None)
                if rol == DOCENTE and docente:
                    docente.user = usuario
                    docente.save(update_fields=["user"])
            nombre = usuario.get_full_name() or usuario.username
            messages.success(request, f"{nombre} ahora tiene el rol {rol}.")
        return redirect("users")
    filas = [
        {"usuario": usuario, "rol": rol_de(usuario), "docente": Instructor.objects.filter(user=usuario).first()}
        for usuario in User.objects.prefetch_related("groups").order_by("first_name", "username")
    ]
    return render(request, "scheduler/usuarios.html", {
        "filas": filas,
        "roles": [(nombre, DESCRIPCIONES[nombre]) for nombre in ROLES],
        "docentes": Instructor.objects.filter(active=True),
    })


def _cuenta_administrable(request, pk):
    """Devuelve la cuenta si el administrador puede desactivarla o eliminarla; si no, None y un mensaje."""
    usuario = get_object_or_404(get_user_model(), pk=pk)
    if usuario == request.user or usuario.is_superuser:
        messages.error(request, "No puedes desactivar ni eliminar tu propia cuenta ni la de un superusuario.")
        return None
    return usuario


@login_required
@permission_required("scheduler.gestionar_roles", raise_exception=True)
def usuario_estado(request, pk):
    """Desactiva o vuelve a activar una cuenta. Una cuenta desactivada no puede iniciar sesión."""
    if request.method != "POST":
        return redirect("users")
    usuario = _cuenta_administrable(request, pk)
    if usuario is not None:
        usuario.is_active = not usuario.is_active
        usuario.save(update_fields=["is_active"])
        nombre = usuario.get_full_name() or usuario.username
        if usuario.is_active:
            messages.success(request, f"La cuenta de {nombre} está activa de nuevo.")
        else:
            messages.success(request, f"La cuenta de {nombre} quedó desactivada: ya no puede iniciar sesión.")
    return redirect("users")


@login_required
@permission_required("scheduler.gestionar_roles", raise_exception=True)
def usuario_eliminar(request, pk):
    """Pide confirmación y elimina la cuenta. Sus sesiones programadas se conservan."""
    usuario = _cuenta_administrable(request, pk)
    if usuario is None:
        return redirect("users")
    nombre = usuario.get_full_name() or usuario.username
    if request.method == "POST":
        usuario.delete()
        messages.success(request, f"La cuenta de {nombre} se eliminó.")
        return redirect("users")
    return render(request, "scheduler/usuario_eliminar.html", {
        "usuario": usuario,
        "nombre": nombre,
        "rol": rol_de(usuario),
        "docente": Instructor.objects.filter(user=usuario).first(),
    })
