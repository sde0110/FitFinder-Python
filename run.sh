#!/bin/bash
# CareerBot 실행 스크립트 (가상환경 자동 활성화)

set -e

# 스크립트 디렉토리로 이동
cd "$(dirname "$0")"

# 가상환경이 없으면 생성
if [ ! -d "venv" ]; then
    echo "⚠️  가상환경이 없습니다. setup.sh를 먼저 실행하세요."
    echo "   ./setup.sh"
    exit 1
fi

# 가상환경 활성화
source venv/bin/activate

# 메인 스크립트 실행
python src/main.py "$@"

