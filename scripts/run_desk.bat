@echo off
rem Macro Desk scheduled run: fetch every source, derive, evaluate rules, export site data.
rem Log: data\scheduler.log. Register or remove with the commands in README.md (section "Scheduler").
cd /d "%~dp0.."
if not exist "data" mkdir "data"
echo [%DATE% %TIME%] start >> "data\scheduler.log"
".venv\Scripts\python.exe" -m desk.cli build >> "data\scheduler.log" 2>&1
echo [%DATE% %TIME%] done >> "data\scheduler.log"
