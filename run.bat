@echo off
REM CareerBot 실행 스크립트 (Windows, 가상환경 자동 활성화)

cd /d "%~dp0"

REM 가상환경이 없으면 생성
if not exist "venv" (
    echo ⚠️  가상환경이 없습니다. setup.bat를 먼저 실행하세요.
    echo    setup.bat
    pause
    exit /b 1
)

REM 가상환경 활성화
call venv\Scripts\activate.bat

REM 메인 스크립트 실행
python src/main.py %*

