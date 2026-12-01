@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
title Gospel

set "PY="
py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY (
  python --version >nul 2>nul && set "PY=python"
)
if not defined PY (
  echo.
  echo [안내] 파이썬이 설치되어 있지 않습니다.
  echo   1. https://www.python.org/downloads/ 에서 파이썬 3.12를 내려받아 설치하세요.
  echo   2. 설치 첫 화면에서 "Add python.exe to PATH"에 꼭 체크하세요.
  echo   3. 설치가 끝나면 이 파일을 다시 실행하세요.
  echo.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/3] 전용 작업 공간을 만드는 중입니다...
  %PY% -m venv .venv
  if errorlevel 1 goto :fail
)

if not exist ".venv\installed.txt" (
  echo [2/3] 필요한 프로그램을 내려받는 중입니다. 처음 한 번만 하며 몇 분 걸립니다...
  ".venv\Scripts\python.exe" -m pip install --upgrade pip --quiet
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 goto :fail
  echo [3/3] 악보 인식 모델을 내려받는 중입니다. 처음 한 번만 합니다...
  ".venv\Scripts\python.exe" -m homr.main --init
  if errorlevel 1 goto :fail
  echo ok> ".venv\installed.txt"
)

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
