@echo off
cd /d "%~dp0"
echo Installing JARVO. The first time takes a few minutes...

if exist ".venv\Scripts\python.exe" goto packages
for %%V in (313 312 311) do (
    if exist "%LocalAppData%\Programs\Python\Python%%V\python.exe" (
        "%LocalAppData%\Programs\Python\Python%%V\python.exe" -m venv .venv || goto failed
        goto packages
    )
)
py -3 --version >nul 2>&1 && (
    py -3 -m venv .venv || goto failed
    goto packages
)
python --version >nul 2>&1 || goto nopython
python -m venv .venv || goto failed

:packages
".venv\Scripts\python.exe" -m pip install --upgrade pip || goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
powershell -NoProfile -ExecutionPolicy Bypass -File "create_shortcut.ps1" || goto failed

echo.
echo Done. Open JARVO from the desktop icon.
start "" ".venv\Scripts\pythonw.exe" "main.py"
pause
exit /b 0

:nopython
echo Python not found. Install Python 3.12 and tick "Add Python to PATH".
pause
exit /b 1

:failed
echo.
echo Install failed. Take a screenshot of the error above.
pause
exit /b 1
