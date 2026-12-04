@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel% equ 0 (
  py -3 build.py
) else (
  python build.py
)
if errorlevel 1 echo Build failed. Check Python and the article JSON file.
pause
