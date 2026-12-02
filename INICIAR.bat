@echo off
cd /d "%~dp0"
title LEONIDA INTELLIGENCE
where py >nul 2>&1
if not errorlevel 1 (
    set "PY=py -3"
) else (
    set "PY=python"
)
if not exist ".venv\Scripts\python.exe" (
    echo Creando entorno virtual...
    %PY% -m venv .venv
    if errorlevel 1 goto error
)
echo Comprobando dependencias...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error
echo Abriendo Leonida Intelligence...
".venv\Scripts\python.exe" -m streamlit run app.py
if errorlevel 1 goto error
exit /b 0
:error
echo No se pudo iniciar. Revisa Python, internet y los errores mostrados.
pause
exit /b 1
