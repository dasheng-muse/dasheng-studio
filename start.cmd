@echo off
setlocal
cd /d "%~dp0"
if not exist "ComfyUI_windows_portable\python_embeded\python.exe" (
 echo Please install ComfyUI Portable first. See README.md
 pause
 exit /b 1
)
"ComfyUI_windows_portable\python_embeded\python.exe" -s -u studio.py
if errorlevel 1 pause
