@echo off
setlocal
pushd "%~dp0"
if errorlevel 1 goto failed
set "ENV=.venv\707-314"
set "PY=%ENV%\Scripts\python.exe"
if exist "%PY%" goto installed
echo Creating a local Python 3.14 environment...
py -3.14 -c "import sys; sys.exit(sys.version_info[:2] != (3,14))" >nul 2>&1
if not errorlevel 1 goto launcher
python -c "import sys; sys.exit(sys.version_info[:2] != (3,14))" >nul 2>&1
if errorlevel 1 goto missing
python -m venv "%ENV%"
if errorlevel 1 goto failed
goto installed
:launcher
py -3.14 -m venv "%ENV%"
if errorlevel 1 goto failed
:installed
"%PY%" -V
if errorlevel 1 goto failed
"%PY%" -c "from importlib.metadata import version; import rocketpy; assert version('rocketpy')=='1.14.0'" >nul 2>&1
if not errorlevel 1 goto test
echo Installing the Python dependencies...
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto failed
:test
"%PY%" -m unittest discover -s tests -v
if errorlevel 1 goto failed
"%PY%" run.py --open
if errorlevel 1 goto failed
popd
echo Done. The report is in results\index.html.
pause
exit /b 0
:missing
echo Python 3.14 was not found. Check py -3.14 --version or python --version.
:failed
echo See the first error above for details.
echo The precomputed results\index.html also opens directly without Python.
pause
exit /b 1
