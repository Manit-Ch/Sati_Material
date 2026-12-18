@echo off
cd /d "%~dp0"
set "PYW=%LOCALAPPDATA%\Programs\Python\Python314\pythonw.exe"
if exist "%PYW%" (
    start "" "%PYW%" "Sati_Material_v2.py"
) else (
    start "" pythonw "Sati_Material_v2.py"
)

