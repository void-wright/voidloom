@echo off
REM voidloom -- Windows shim for the LLM's memory toolkit.
REM Mirrors the POSIX `voidloom` bash shim: runs the package in place (no pip
REM install) by putting the package's PARENT dir on PYTHONPATH and starting the
REM package from there, so the toolkit runs straight from the source tree
REM alongside the brain. Install: copy/point this onto PATH, or add the dir that
REM contains voidloom\ to PATH.
setlocal EnableExtensions
rem NOTHING THAT LIES IN THE CURRENT FOLDER MAY BE RUN (1.3.3). cmd.exe looks there for a program before PATH, unless this
rem is set; Python looks there for every module when it is started with -m or -c, so the calls below drop that entry
rem before the first import that is not built in. An inherited PYTHONPATH is not passed on: one empty part of it means
rem the current folder, and this batch file has no safe way to split it.
set "NoDefaultCurrentDirectoryInExePath=1"
set "PKG_DIR=%~dp0"
if "%PKG_DIR:~-1%"=="\" set "PKG_DIR=%PKG_DIR:~0,-1%"
for %%I in ("%PKG_DIR%\..") do set "PARENT_DIR=%%~fI"
set "PYTHONPATH=%PARENT_DIR%"
rem CRUCIBLE-3 D7-F3 / U4: this line carried the UNIX redirect `>/dev/null 2>/dev/null`
rem in a BATCH file, so `where` could never succeed, the && branch never ran, and every
rem invocation fell through to `py -3` after printing a stray error. install.ps1:176
rem generates the CORRECT spelling -- the right version existed and the shipped copy
rem was never updated to match.
rem B2 class (iteration 2): THE INTERPRETER THE INSTALL CHOSE, not the first python on PATH. A Tier 1 that lives in
rem the brain's venv is invisible to PATH, so the CLI answered at Tier 0. Order, as the POSIX launcher:
rem   1. <brain>\INSTALL_RECORD interpreter= (written by install.sh; install.ps1 writes none today),
rem   2. <brain>\venv\Scripts\python.exe (the venv install.ps1 builds),
rem   3. python / py -3 on PATH, as before.
set "VL_PY="
if exist "%PARENT_DIR%\INSTALL_RECORD" for /f "usebackq tokens=1,* delims==" %%A in ("%PARENT_DIR%\INSTALL_RECORD") do if /i "%%A"=="interpreter" set "VL_PY=%%B"
if defined VL_PY if not exist "%VL_PY%" set "VL_PY="
if defined VL_PY if exist "%VL_PY%\*" set "VL_PY="
if not defined VL_PY if exist "%PARENT_DIR%\venv\Scripts\python.exe" set "VL_PY=%PARENT_DIR%\venv\Scripts\python.exe"
rem ERRORLEVEL is read on its OWN line: in one line with the call, %ERRORLEVEL% expands before the call runs.
if not defined VL_PY goto :vl_path_python
"%VL_PY%" -c "import sys; sys.path[:]=[p for p in sys.path if p]; import runpy; runpy.run_module('voidloom', run_name='__main__', alter_sys=True)" %*
exit /b %ERRORLEVEL%
:vl_path_python
"%SystemRoot%\System32\where.exe" $PATH:python >nul 2>nul || goto :vl_py_launcher
python -c "import sys; sys.path[:]=[p for p in sys.path if p]; import runpy; runpy.run_module('voidloom', run_name='__main__', alter_sys=True)" %*
exit /b %ERRORLEVEL%
:vl_py_launcher
py -3 -c "import sys; sys.path[:]=[p for p in sys.path if p]; import runpy; runpy.run_module('voidloom', run_name='__main__', alter_sys=True)" %*
exit /b %ERRORLEVEL%
