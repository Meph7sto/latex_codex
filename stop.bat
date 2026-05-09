@echo off
setlocal

set "ROOT=%~dp0"
set "BACKEND=%ROOT%backend"
set "FRONTEND=%ROOT%frontend"

echo Stopping Local Codex LaTeX Editor...
echo.

powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$backend = [Regex]::Escape('%BACKEND%');" ^
  "$frontend = [Regex]::Escape('%FRONTEND%');" ^
  "$targets = Get-CimInstance Win32_Process | Where-Object { " ^
  "  ($_.CommandLine -match 'uvicorn' -and $_.CommandLine -match 'latex_editor.main:app') -or " ^
  "  ($_.CommandLine -match 'vite' -and $_.CommandLine -match $frontend) -or " ^
  "  ($_.CommandLine -match 'npm run dev' -and $_.CommandLine -match $frontend) " ^
  "};" ^
  "if (-not $targets) { Write-Host 'No matching backend or frontend processes found.'; exit 0 }" ^
  "$targets | ForEach-Object { Write-Host ('Stopping PID ' + $_.ProcessId + ': ' + $_.Name); Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"

echo.
echo Done.
pause
