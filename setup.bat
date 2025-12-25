@echo off
REM CareerBot 가상환경 설정 스크립트 (Windows)

echo 🚀 CareerBot 가상환경 설정을 시작합니다...

REM 가상환경이 없으면 생성
if not exist "venv" (
    echo 📦 가상환경 생성 중...
    python -m venv venv
    echo ✅ 가상환경 생성 완료
) else (
    echo ✅ 기존 가상환경 발견
)

REM 가상환경 활성화
echo 🔌 가상환경 활성화 중...
call venv\Scripts\activate.bat

REM pip 업그레이드
echo ⬆️  pip 업그레이드 중...
python -m pip install --upgrade pip

REM 패키지 설치
echo 📥 패키지 설치 중...
pip install -r requirements.txt

REM Playwright 브라우저 설치 (필요한 경우)
where playwright >nul 2>&1
if %errorlevel% == 0 (
    echo 🌐 Playwright 브라우저 설치 중...
    playwright install chromium
)

echo.
echo ✅ 설정 완료!
echo.
echo 가상환경을 활성화하려면 다음 명령을 실행하세요:
echo   venv\Scripts\activate.bat
echo.
echo 또는 run.bat 스크립트를 사용하세요:
echo   run.bat

pause

