@echo off
setlocal

set "ROOT=%~dp0"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"
set "URL=http://127.0.0.1:5173"

echo Starting Local Codex LaTeX Editor...
echo.

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python was not found on PATH.
  pause
  exit /b 1
)

where npm >nul 2>nul
if errorlevel 1 (
  echo [ERROR] npm was not found on PATH.
  pause
  exit /b 1
)

if not exist "%FRONTEND%\node_modules" (
  echo Installing frontend dependencies...
  pushd "%FRONTEND%" || exit /b 1
  call npm install
  if errorlevel 1 (
    popd
    echo [ERROR] npm install failed.
    pause
    exit /b 1
  )
  popd
)

echo Starting FastAPI backend on http://127.0.0.1:8000
start "Latex Editor Backend" cmd /k "cd /d ""%BACKEND%"" && python -m uvicorn latex_editor.main:app --host 127.0.0.1 --port 8000"

echo Starting Vue frontend on %URL%
start "Latex Editor Frontend" cmd /k "cd /d ""%FRONTEND%"" && npm run dev -- --host 127.0.0.1 --port 5173"

timeout /t 3 /nobreak >nul
start "" "%URL%"

echo.
echo Started. Keep the backend and frontend command windows open while using the editor.
echo Frontend: %URL%
echo Backend:  http://127.0.0.1:8000
echo.
pause
