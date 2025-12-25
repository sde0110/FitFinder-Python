#!/bin/bash
# CareerBot 가상환경 설정 스크립트

set -e

echo "🚀 CareerBot 가상환경 설정을 시작합니다..."

# 가상환경이 없으면 생성
if [ ! -d "venv" ]; then
    echo "📦 가상환경 생성 중..."
    python3 -m venv venv
    echo "✅ 가상환경 생성 완료"
else
    echo "✅ 기존 가상환경 발견"
fi

# 가상환경 활성화
echo "🔌 가상환경 활성화 중..."
source venv/bin/activate

# pip 업그레이드
echo "⬆️  pip 업그레이드 중..."
pip install --upgrade pip

# 패키지 설치
echo "📥 패키지 설치 중..."
pip install -r requirements.txt

# Playwright 브라우저 설치 (필요한 경우)
if command -v playwright &> /dev/null; then
    echo "🌐 Playwright 브라우저 설치 중..."
    playwright install chromium
fi

echo ""
echo "✅ 설정 완료!"
echo ""
echo "가상환경을 활성화하려면 다음 명령을 실행하세요:"
echo "  source venv/bin/activate"
echo ""
echo "또는 run.sh 스크립트를 사용하세요:"
echo "  ./run.sh"

