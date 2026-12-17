@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if not exist "work\site\index.html" (
 echo Run Start.cmd first.
 pause
 exit /b 1
)
"%LOCALAPPDATA%\SabaArc13\env\Scripts\python.exe" serve.py
