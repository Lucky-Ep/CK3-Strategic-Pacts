@echo off
setlocal
for %%M in (pact_bridge pact_feed pact_language pact_models pact_paths pact_surface pact_window resolve_targets) do (
    if not exist "%~dp0tools\%%M.py" (
        echo Missing tools\%%M.py. Extract the entire Strategic Pacts companion ZIP.
        pause
        exit /b 1
    )
)
where py.exe >nul 2>&1
if not errorlevel 1 (
    py.exe -3 -I -B -c "import sys, tkinter, pathlib, subprocess; sys.exit(1) if sys.version_info < (3,10) else subprocess.Popen([str(pathlib.Path(sys.executable).with_name('pythonw.exe')), '-B', '-X', 'utf8', sys.argv[1]])" "%~dp0tools\pact_window.py"
    if not errorlevel 1 exit /b 0
)
where python.exe >nul 2>&1
if not errorlevel 1 (
    python.exe -I -B -c "import sys, tkinter, pathlib, subprocess; sys.exit(1) if sys.version_info < (3,10) else subprocess.Popen([str(pathlib.Path(sys.executable).with_name('pythonw.exe')), '-B', '-X', 'utf8', sys.argv[1]])" "%~dp0tools\pact_window.py"
    if not errorlevel 1 exit /b 0
)
echo Install Python 3.10+ for Windows with Tk and pythonw.exe. Enable py or python on PATH.
pause
exit /b 1
