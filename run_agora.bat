@echo off
cd /d "%~dp0"
set "PYTHON_EXE=C:\Users\Mayer Gomez\AppData\Local\Programs\Python\Python313\python.exe"
if not exist "%PYTHON_EXE%" (
  set "PYTHON_EXE=C:\Users\Mayer Gomez\AppData\Local\Programs\Python\Python315\python.exe"
)
if not exist "%PYTHON_EXE%" (
  echo No se encontro Python en este equipo.
  echo Instala Python 3.11 o superior y vuelve a ejecutar este archivo.
  pause
  exit /b 1
)
set PYTHONUTF8=1
"%PYTHON_EXE%" -c "import socket,sys; s=socket.socket(); s.settimeout(2); sys.exit(s.connect_ex(('127.0.0.1',3307)))"
if errorlevel 1 (
  echo No se pudo conectar con MySQL en el puerto 3307.
  echo Abre el Panel de Control de XAMPP y pulsa Start en MySQL, luego vuelve a ejecutar este archivo.
  pause
  exit /b 1
)
"%PYTHON_EXE%" manage.py migrate
if errorlevel 1 (
  echo No se pudo preparar la base de datos agora_db. Revisa que MySQL de XAMPP este encendido.
  pause
  exit /b 1
)
echo.
echo Abre en el navegador: http://127.0.0.1:8000/
echo Para detener la web, cierra esta ventana.
"%PYTHON_EXE%" manage.py runserver 127.0.0.1:8000
pause
