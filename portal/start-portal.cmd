@echo off
rem Starts the order management portal (http://localhost:8090). Close this window or press Ctrl+C to stop it.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0portal.ps1" %*
