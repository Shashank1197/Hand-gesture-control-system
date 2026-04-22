@echo off
start "Gesture Backend" cmd /k "%~dp0start-backend.bat"
start "Gesture Frontend" cmd /k "%~dp0start-frontend.bat"
start "Gesture AI" cmd /k "%~dp0start-ai.bat"
