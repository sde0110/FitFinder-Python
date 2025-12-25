# 🚀 빠른 시작 가이드

## 1단계: 저장소 클론 및 설정

```bash
# 저장소 클론
git clone https://github.com/sde0110/FitFinder-Python.git
cd FitFinder-Python

# 가상환경 자동 설정 (macOS/Linux)
./setup.sh

# 또는 Windows
setup.bat
```

## 2단계: 환경 변수 설정

```bash
# 환경 변수 파일 복사
cp .env.example .env

# .env 파일 편집하여 Notion API 키 설정
# NOTION_API_KEY=your_notion_api_key_here
```

## 3단계: 실행

```bash
# 대화형 모드로 실행 (macOS/Linux)
./run.sh

# 또는 Windows
run.bat

# 또는 직접 실행
source venv/bin/activate  # Windows: venv\Scripts\activate
python src/main.py
```

## 4단계: 이력서 입력

프로그램 실행 시 다음 중 선택:

1. **Notion 링크**: Notion 페이지 URL 입력
2. **PDF 파일**: 로컬 PDF 파일 경로 입력

예시:
```bash
# Notion 링크 사용
python src/main.py --source-type notion --source "https://notion.so/..."

# PDF 파일 사용
python src/main.py --source-type pdf --source "/path/to/resume.pdf"
```

## 다음 단계

- ✅ 이력서 입력 완료
- ⏳ 키워드 추출 모듈 구현 예정
- ⏳ 채용 공고 스크래퍼 구현 예정
- ⏳ 매칭 엔진 구현 예정
- ⏳ 자소서 생성기 구현 예정

## 문제 해결

### 모듈을 찾을 수 없다는 오류

```bash
# 가상환경이 활성화되어 있는지 확인
which python  # venv/bin/python을 가리켜야 함

# 가상환경 재활성화
source venv/bin/activate  # Windows: venv\Scripts\activate

# 패키지 재설치
pip install -r requirements.txt
```

### Notion API 오류

- `.env` 파일에 올바른 API 키가 설정되어 있는지 확인
- Notion Integration이 페이지에 연결되어 있는지 확인

### PDF 파싱 오류

- PDF 파일이 손상되지 않았는지 확인
- 텍스트 기반 PDF인지 확인 (이미지 스캔 PDF는 OCR 필요)

