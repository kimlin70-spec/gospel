@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title Gospel

rem 이미 만든 작업 공간이 맞지 않는 파이썬으로 만들어졌으면 지우고 다시 만든다.
if not exist ".venv\Scripts\python.exe" goto :pick
".venv\Scripts\python.exe" tools\pycheck.py >nul 2>nul
if not errorlevel 1 goto :install
echo 이전에 만든 작업 공간이 맞지 않아 다시 만듭니다...
rmdir /s /q ".venv"

:pick
set "PY="
for %%V in (3.13 3.12 3.11 3.10) do if not defined PY py -%%V tools\pycheck.py >nul 2>nul && set "PY=py -%%V"
if not defined PY python tools\pycheck.py >nul 2>nul && set "PY=python"
if defined PY goto :venv

echo.
echo [안내] 이 프로그램에 맞는 파이썬을 찾지 못했습니다.
echo        파이썬 3.13 64비트 버전이 필요합니다. 지금 설치된 파이썬은 그대로 두어도 됩니다.
echo.
echo   1. https://www.python.org/downloads/windows/ 를 엽니다.
echo   2. Python 3.13 항목의 "Windows installer 64-bit" 를 내려받아 설치합니다.
echo   3. 설치가 끝나면 이 파일을 다시 실행합니다.
echo.
pause
exit /b 1

:venv
echo [1/3] 전용 작업 공간을 만드는 중입니다...
%PY% -m venv .venv
if errorlevel 1 goto :fail

:install
if exist ".venv\installed.txt" goto :run
echo [2/3] 필요한 프로그램을 내려받는 중입니다. 처음 한 번만 하며 몇 분 걸립니다...
".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :fail
echo [3/3] 악보 인식 모델을 내려받는 중입니다. 처음 한 번만 합니다...
".venv\Scripts\python.exe" -m homr.main --init
if errorlevel 1 goto :fail
echo ok> ".venv\installed.txt"

:run
".venv\Scripts\python.exe" run_local.py
echo.
echo 서버가 꺼졌습니다.
pause
exit /b 0

:fail
echo.
echo [오류] 설치 중 문제가 생겼습니다. 인터넷 연결을 확인한 뒤 다시 실행해 주세요.
echo        계속 안 되면 이 창의 내용을 사진으로 찍어 알려 주세요.
echo.
pause
exit /b 1
