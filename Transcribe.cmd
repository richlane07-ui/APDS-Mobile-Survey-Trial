@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run Setup.cmd first.& pause & exit /b 1)
set /p "MEDIA=Enter full path to survey audio file (without quotes): "
set /p "REGISTER=Enter full path to matching JSON register, or press Enter to skip: "
if defined REGISTER (.venv\Scripts\python.exe transcribe.py "%MEDIA%" --register "%REGISTER%") else (.venv\Scripts\python.exe transcribe.py "%MEDIA%")
if errorlevel 1 echo Transcription failed. Review the error above.
pause
