@echo off
cd /d "%~dp0"
set "PY=%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
if exist "%PY%" (
    "%PY%" "Sati_Material_v2.py"
) else (
    python "Sati_Material_v2.py"
)
pause

