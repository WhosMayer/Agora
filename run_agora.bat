@echo off
cd /d "%~dp0"
set "PYTHON_EXE="
for %%V in (3.13 3.12 3.11) do (
  if not defined PYTHON_EXE py -%%V -c "" >nul 2>nul && set "PYTHON_EXE=py -%%V"
)
if not defined PYTHON_EXE where python >nul 2>nul && set "PYTHON_EXE=python"
if not defined PYTHON_EXE (
  echo No se encontro Python en este equipo.
  echo Instala Python 3.11 o superior desde python.org y vuelve a ejecutar este archivo.
  pause
  exit /b 1
)
set PYTHONUTF8=1
%PYTHON_EXE% -c "import socket,sys; s=socket.socket(); s.settimeout(2); sys.exit(s.connect_ex(('127.0.0.1',3307)))"
if errorlevel 1 (
  echo No se pudo conectar con MySQL en el puerto 3307.
  echo Abre el Panel de Control de XAMPP y pulsa Start en MySQL, luego vuelve a ejecutar este archivo.
  pause
  exit /b 1
)
%PYTHON_EXE% -c "import sys; sys.path.insert(0, '.vendor'); import django, MySQLdb" 2>nul || %PYTHON_EXE% -m pip install -r requirements.txt
%PYTHON_EXE% manage.py migrate
if errorlevel 1 (
  echo No se pudo preparar la base de datos agora_db.
  echo Revisa que MySQL de XAMPP este encendido y que la contrasena de MySQL este escrita en el archivo .env ^(AGORA_DB_PASSWORD^).
  pause
  exit /b 1
)
echo.
echo Abre en el navegador: http://127.0.0.1:8000/
echo Para detener la web, cierra esta ventana.
%PYTHON_EXE% manage.py runserver 127.0.0.1:8000
pause
