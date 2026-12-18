@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PYTHONNOUSERSITE=1"
set "HF_HUB_DISABLE_TELEMETRY=1"
set "HF_HUB_DISABLE_SYMLINKS_WARNING=1"
set "HF_HUB_DISABLE_XET=1"
set "TOOLS=%LOCALAPPDATA%\SabaArc13"
set "UV_PYTHON_INSTALL_DIR=%TOOLS%\python"
set "PY=%TOOLS%\env\Scripts\python.exe"
set "UV=%TOOLS%\uv.exe"
if not exist "%TOOLS%" mkdir "%TOOLS%"
echo [1/4] Checking Intel Arc and installing verified uv...
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; if(-not [Environment]::Is64BitOperatingSystem){throw 'Windows x64 required'}; Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion; if(-not (Test-Path -LiteralPath $env:UV)){ $z=Join-Path $env:TOOLS 'uv.zip'; $ProgressPreference='SilentlyContinue'; Invoke-WebRequest -UseBasicParsing 'https://github.com/astral-sh/uv/releases/download/0.13.9/uv-x86_64-pc-windows-msvc.zip' -OutFile $z; if((Get-FileHash -Algorithm SHA256 -LiteralPath $z).Hash -ne 'edd61f7f5728a56cc62455386661860bdfc7bab65872f39b0c25bdcc1d8e1beb'){throw 'uv SHA256 mismatch'}; Expand-Archive -LiteralPath $z -DestinationPath $env:TOOLS -Force }"
if errorlevel 1 goto fail
echo [2/4] Preparing isolated Python 3.12...
if not exist "%PY%" "%UV%" venv --managed-python --python 3.12 "%TOOLS%\env"
if errorlevel 1 goto fail
echo [3/4] Installing locked Intel XPU and image packages...
"%UV%" pip install --python "%PY%" --require-hashes --only-binary :all: --index https://download.pytorch.org/whl/xpu --default-index https://pypi.org/simple --index-strategy unsafe-best-match -r requirements.txt
if errorlevel 1 goto fail
echo [4/4] Starting local generation and quality checks...
"%PY%" batch.py %*
if errorlevel 1 goto fail
if /I "%~1"=="--check" goto done
if /I "%~1"=="--benchmark" goto done
call preview.cmd
:done
pause
exit /b 0
:fail
echo Not complete. Review the error above. Re-run to resume.
pause
exit /b 1
