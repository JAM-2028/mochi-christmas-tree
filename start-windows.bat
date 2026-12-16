@echo off
cd /d "%~dp0"
if not exist index.html (
  echo index.html not found. Building it first...
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python 3 is required: https://www.python.org/downloads/
    pause
    exit /b 1
  )
  python tools\apply_night.py || (echo build failed & pause & exit /b 1)
)
start "" http://localhost:8080/index.html
python -m http.server 8080
