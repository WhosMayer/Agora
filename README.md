# Ágora Django

Sistema funcional de programación académica desarrollado con Django 5.2 y MySQL (MariaDB 10.11 de XAMPP).

Proyecto Integrador I · Repositorio: https://github.com/WhosMayer/Agora

## Integrantes

- Mayer Gómez
- Milton Muñoz
- Santiago Salamanca
- Sebastián Reyes
- Felipe Torres

## Base de datos (XAMPP + MySQL)

| Dato | Valor |
| --- | --- |
| Servidor | MariaDB 10.11 de XAMPP, `127.0.0.1`, puerto **3307** |
| Base de datos | `agora_db` (utf8mb4) |
| Usuario de MySQL | `agora` (lo usa Django para conectarse; no es la cuenta para entrar a Ágora) |
| Administrar | phpMyAdmin: `http://localhost/phpmyadmin/` |

Antes de iniciar Ágora, abre el Panel de Control de XAMPP y pulsa **Start** en MySQL.

Los datos de conexión y la clave secreta se guardan en el archivo `.env`, que no se sube a git. La primera vez que se ejecuta Ágora, `.env` se crea a partir de `.env.example` y la clave secreta se genera sola; solo hay que escribir la contraseña de MySQL en `AGORA_DB_PASSWORD=`. Variables disponibles: `AGORA_DB_NAME`, `AGORA_DB_USER`, `AGORA_DB_PASSWORD`, `AGORA_DB_HOST`, `AGORA_DB_PORT`, `AGORA_DEBUG` y `AGORA_SECRET_KEY`. Para volver temporalmente a SQLite: `$env:AGORA_DB = "sqlite"`.

Crear la base en otro equipo (desde la consola de MySQL o la pestaña SQL de phpMyAdmin), cambiando `tu-contraseña` por una contraseña propia:

```sql
CREATE DATABASE agora_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'agora'@'localhost' IDENTIFIED BY 'tu-contraseña';
CREATE USER 'agora'@'127.0.0.1' IDENTIFIED BY 'tu-contraseña';
GRANT ALL PRIVILEGES ON agora_db.* TO 'agora'@'localhost';
GRANT ALL PRIVILEGES ON agora_db.* TO 'agora'@'127.0.0.1';
GRANT ALL PRIVILEGES ON test_agora_db.* TO 'agora'@'localhost';
GRANT ALL PRIVILEGES ON test_agora_db.* TO 'agora'@'127.0.0.1';
FLUSH PRIVILEGES;
```

Luego escribe esa misma contraseña en el archivo `.env`: `AGORA_DB_PASSWORD=tu-contraseña`.

También puedes importar la base completa, con los datos de demostración, desde `database/agora_db.sql` (phpMyAdmin → Importar, o `mysql -u root -P 3307 -e "source database/agora_db.sql"` desde la carpeta del proyecto).

Django 5.2 requiere MariaDB 10.5 o superior; la MariaDB 10.4 que trae XAMPP por defecto no es compatible.

## Funcionalidades

- Registro de cuentas nuevas (nombre, apellido, correo, usuario y contraseña).
- Inicio de sesión con usuario o correo, y cierre de sesión.
- Recuperación de contraseña con un enlace que vence en 60 minutos (en local, el correo se guarda en la carpeta `correos/`).
- Perfil: cambio de datos y de contraseña confirmando la actual.
- Seguridad: máximo 6 intentos por minuto en acceso, registro y recuperación; contraseñas de mínimo 8 caracteres que no sean comunes ni solo números; sesión de 2 horas.
- Siete roles de usuario (Taller 1): administrador académico, coordinador académico, diseñador curricular, jefe de departamento, administrador logístico, programador académico y docente. Cada rol ve solo las pantallas y acciones que le corresponden.
- Pantalla **Usuarios y roles** (`/usuarios/`) para que el administrador académico asigne roles, vincule cada cuenta de docente con su perfil y desactive, vuelva a activar o elimine cuentas (con confirmación). Las cuentas nuevas empiezan como Docente.
- Panel con indicadores y próximas sesiones.
- Creación, consulta, edición y eliminación de sesiones.
- Validación de cruces por ficha, docente y ambiente.
- Calendario semanal navegable.
- Cálculo de carga horaria por docente.
- Exportación de la carga horaria a CSV.
- Panel administrativo de Django.
- Diseño adaptable y navegación accesible.

## Iniciar el proyecto

En Windows, la forma más rápida es ejecutar `run_agora.bat` (con MySQL de XAMPP encendido).

También puede iniciarse desde una terminal ubicada en la carpeta del proyecto:

```powershell
python manage.py runserver
```

Después, abre `http://127.0.0.1:8000/`.

## Acceso de demostración

`python manage.py seed_demo` crea una cuenta por cada rol. Todas usan la contraseña `agora` y también se puede ingresar con el usuario (la parte antes de la arroba).

| Correo | Contraseña | Rol |
|---|---|---|
| `mayergomez@agora.com` | `agora` | Administrador académico |
| `coordinador@agora.com` | `agora` | Coordinador académico |
| `disenador@agora.com` | `agora` | Diseñador curricular |
| `jefe@agora.com` | `agora` | Jefe de departamento |
| `logistico@agora.com` | `agora` | Administrador logístico |
| `programador@agora.com` | `agora` | Programador académico |
| `docente@agora.com` | `agora` | Docente (vinculada con Ana Torres) |

Son cuentas solo para la demostración; las cuentas nuevas creadas con «Crear cuenta» deben cumplir las reglas de contraseña.

El panel administrativo está disponible en `http://127.0.0.1:8000/admin/`.

## Preparar en otro computador

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # luego escribe la contraseña de MySQL en AGORA_DB_PASSWORD
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```
