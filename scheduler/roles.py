"""Roles de Ágora: los siete tipos de usuario definidos en el Taller 1.

Cada rol es un grupo de Django con permisos concretos. Las vistas preguntan por permisos
(por ejemplo, ``scheduler.add_academicsession``), nunca por el nombre del rol, así que cambiar
lo que puede hacer un rol solo exige tocar la tabla PERMISOS.
"""

from django.contrib.auth.models import Group, Permission

ADMINISTRADOR_ACADEMICO = "Administrador académico"
COORDINADOR_ACADEMICO = "Coordinador académico"
DISENADOR_CURRICULAR = "Diseñador curricular"
JEFE_DEPARTAMENTO = "Jefe de departamento"
ADMINISTRADOR_LOGISTICO = "Administrador logístico"
PROGRAMADOR_ACADEMICO = "Programador académico"
DOCENTE = "Docente"

# Orden del Taller 1; también es el orden en que se muestran.
ROLES = [
    ADMINISTRADOR_ACADEMICO,
    COORDINADOR_ACADEMICO,
    DISENADOR_CURRICULAR,
    JEFE_DEPARTAMENTO,
    ADMINISTRADOR_LOGISTICO,
    PROGRAMADOR_ACADEMICO,
    DOCENTE,
]

DESCRIPCIONES = {
    ADMINISTRADOR_ACADEMICO: "Todo el sistema: programación, datos maestros y cuentas de los usuarios (roles, desactivar y eliminar).",
    COORDINADOR_ACADEMICO: "Programa sesiones, revisa la carga horaria y gestiona a los docentes.",
    DISENADOR_CURRICULAR: "Gestiona fichas y programas; consulta la programación.",
    JEFE_DEPARTAMENTO: "Consulta la programación y la carga horaria de los docentes.",
    ADMINISTRADOR_LOGISTICO: "Gestiona los ambientes; consulta la programación.",
    PROGRAMADOR_ACADEMICO: "Programa, edita y elimina sesiones; revisa la carga horaria.",
    DOCENTE: "Consulta solo sus propias sesiones.",
}

SESIONES = ["view_academicsession", "add_academicsession", "change_academicsession", "delete_academicsession"]
CONSULTA = ["view_academicsession", "ver_toda_programacion"]

PERMISOS = {
    COORDINADOR_ACADEMICO: SESIONES + ["ver_toda_programacion", "ver_carga_horaria",
                                       "view_instructor", "add_instructor", "change_instructor",
                                       "view_cohort", "view_room"],
    DISENADOR_CURRICULAR: CONSULTA + ["view_cohort", "add_cohort", "change_cohort"],
    JEFE_DEPARTAMENTO: CONSULTA + ["ver_carga_horaria", "view_instructor"],
    ADMINISTRADOR_LOGISTICO: CONSULTA + ["view_room", "add_room", "change_room"],
    PROGRAMADOR_ACADEMICO: SESIONES + ["ver_toda_programacion", "ver_carga_horaria",
                                       "view_cohort", "view_instructor", "view_room"],
    DOCENTE: ["view_academicsession"],
}

# Roles que gestionan datos maestros y por eso entran al panel de administración.
ROLES_CON_PANEL = {ADMINISTRADOR_ACADEMICO, COORDINADOR_ACADEMICO, DISENADOR_CURRICULAR, ADMINISTRADOR_LOGISTICO}


def crear_roles(**kwargs):
    """Crea o actualiza los siete grupos con sus permisos. Se ejecuta después de cada migrate."""
    propios = Permission.objects.filter(content_type__app_label="scheduler")
    for nombre in ROLES:
        grupo, _ = Group.objects.get_or_create(name=nombre)
        if nombre == ADMINISTRADOR_ACADEMICO:
            # Puede ver usuarios en el panel, pero no editarlos allí: así no puede volverse superusuario.
            # Los roles se asignan en la pantalla Usuarios y roles (permiso gestionar_roles).
            permisos = list(propios) + list(
                Permission.objects.filter(content_type__app_label="auth", codename__in=["view_user", "view_group"])
            )
        else:
            permisos = list(propios.filter(codename__in=PERMISOS[nombre]))
        grupo.permissions.set(permisos)


def rol_de(user):
    """Nombre del rol del usuario, o None si aún no tiene uno."""
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return ADMINISTRADOR_ACADEMICO
    nombres = set(user.groups.values_list("name", flat=True))
    return next((nombre for nombre in ROLES if nombre in nombres), None)


def asignar_rol(user, nombre):
    """Deja al usuario con un solo rol y ajusta su acceso al panel de administración."""
    if nombre not in ROLES:
        raise ValueError(f"Rol desconocido: {nombre}")
    user.groups.set([Group.objects.get(name=nombre)])
    user.is_staff = user.is_superuser or nombre in ROLES_CON_PANEL
    user.save(update_fields=["is_staff"])
    # Django guarda en caché los permisos del usuario; se limpian para que el cambio aplique ya.
    for cache in ("_perm_cache", "_user_perm_cache", "_group_perm_cache"):
        user.__dict__.pop(cache, None)


def contexto_rol(request):
    """Pone el rol del usuario en todas las plantillas (menú lateral y perfil)."""
    user = getattr(request, "user", None)
    return {"rol_usuario": rol_de(user) if user is not None else None}
