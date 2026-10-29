@echo off
cd /d "%~dp0"
echo Ejecuta primero Abrir BioPulso.cmd. Estos datos son simulados.
.venv\Scripts\python.exe tools\simulate.py
pause
