@echo off
set "PYTHONDONTWRITEBYTECODE=1"
@REM set "PYTHONPATH=%~dp0\script\library"

set "FFPYTHON="
if exist "%ProgramFiles%\FontForgeBuilds\bin\ffpython.exe" (
  set "FFPYTHON=%ProgramFiles%\FontForgeBuilds\bin\ffpython.exe"
) else if exist "%ProgramFiles(x86)%\FontForgeBuilds\bin\ffpython.exe" (
  set "FFPYTHON=%ProgramFiles(x86)%\FontForgeBuilds\bin\ffpython.exe"
) else if exist "E:\Program Files\FontForgeBuilds\bin\ffpython.exe" (
  set "FFPYTHON=E:\Program Files\FontForgeBuilds\bin\ffpython.exe"
)
if not defined FFPYTHON (
  echo 'ffpython.exe' not found.
  exit /b 1
)

"%FFPYTHON%" main.py %*
pause
