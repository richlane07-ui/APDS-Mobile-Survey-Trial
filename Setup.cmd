@echo off
cd /d "%~dp0"
py -3.12 -m venv .venv
if errorlevel 1 goto fail
.venv\Scripts\python.exe -m pip install faster-whisper==1.2.1
if errorlevel 1 goto fail
echo Setup complete.
pause
exit /b 0
:fail
echo Setup failed. Check Python 3.12 and internet access.
pause
exit /b 1
