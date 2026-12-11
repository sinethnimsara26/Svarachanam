@echo off
setlocal
cd /d "%~dp0"
py -3 -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1
if not errorlevel 1 (
  py -3 scripts\serve-prototype.py %*
  goto :result
)
python -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1
if not errorlevel 1 (
  python scripts\serve-prototype.py %*
  goto :result
)
echo Python 3.9 or newer is required. Install Python or make an existing installation available on PATH.
pause
exit /b 1
:result
set "RESULT=%ERRORLEVEL%"
if not "%RESULT%"=="0" pause
exit /b %RESULT%
