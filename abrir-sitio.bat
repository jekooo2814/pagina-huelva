@echo off
setlocal EnableExtensions
cd /d "%~dp0"

python --version >nul 2>nul
if errorlevel 1 (
  echo No se encuentra Python. Instala Python 3 y vuelve a intentarlo.
  pause
  exit /b 1
)

set "PORT=8000"
:findport
netstat -ano | findstr /R /C:":%PORT% .*LISTENING" >nul
if not errorlevel 1 (
  set /a PORT+=1
  goto findport
)

echo.
echo Servidor local: http://127.0.0.1:%PORT%/
echo Se abrira el navegador. Cierra la ventana "Servidor Huelva" para detenerlo.
echo.

start "Servidor Huelva" cmd /k "python -m http.server %PORT% --bind 127.0.0.1"
timeout /t 2 >nul
start "" "http://127.0.0.1:%PORT%/"
exit /b 0
