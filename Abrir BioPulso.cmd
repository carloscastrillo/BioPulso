@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" python -m venv .venv
if errorlevel 1 goto error
.venv\Scripts\python.exe -c "import fastapi, cv2, uvicorn" >nul 2>nul
if errorlevel 1 .venv\Scripts\python.exe -m pip install -r requirements-lock.txt
if errorlevel 1 goto error
.venv\Scripts\python.exe tools\manage.py init
if errorlevel 1 goto error
echo Abre http://127.0.0.1:8000 y copia la clave de data\admin-token.txt.
.venv\Scripts\python.exe tools\manage.py serve
goto end
:error
echo No se ha podido iniciar. Revisa el error anterior y docs\server.md.
:end
pause
