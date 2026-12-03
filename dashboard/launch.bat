@echo off
cd /d "%~dp0"
if exist "%USERPROFILE%\anaconda3\python.exe" (
    "%USERPROFILE%\anaconda3\python.exe" openjuice.py
) else (
    python openjuice.py
)
if errorlevel 1 pause
