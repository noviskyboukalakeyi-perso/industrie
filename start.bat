@echo off
REM Lance API + bridge MQTT + dashboard (contourne la politique d'execution PowerShell)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1"
if errorlevel 1 pause
