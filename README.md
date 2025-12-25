# 🚀 CareerBot - 개인 맞춤형 취업 도우미 RPA 봇

## 📋 프로젝트 개요

CareerBot은 Notion에 저장된 이력서 데이터를 기반으로 채용 공고를 자동 수집하고, 매칭률을 계산하여 최적의 채용 공고를 추천하며, ChatGPT 웹 UI를 활용한 RPA 방식으로 자소서 초안을 자동 생성하는 Python 기반 RPA 시스템입니다.

## 🏗️ 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────────────┐
│                         CareerBot System                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   1. Resume Ingestion                   │
        │   - Notion 링크 또는 PDF 업로드         │
        │   - 기본 정보, 프로젝트, 기술 스택      │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   2. Keyword Extraction & Normalization│
        │   - TF-IDF + n-gram                     │
        │   - 동의어 정규화                        │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   3. Job Posting RPA Scraper            │
        │   - 직행 (Playwright/Selenium)          │
        │   - 원티드 (Playwright/Selenium)        │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   4. Resume-JD Matching Engine          │
        │   - Cosine Similarity                   │
        │   - 가중치: 직무(0.4), 기술(0.4), 산업(0.2)│
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   5. Job Recommendation Logic           │
        │   - 진행중 공고만 필터링                 │
        │   - 매칭률 ≥ 기준값 (기본 70%)           │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   6. Cover Letter Generator (RPA)       │
        │   - ChatGPT 웹 UI 자동화                 │
        │   - 기업별 3개 초안 생성                 │
        └─────────────────────────────────────────┘
                              │
                              ▼
        ┌─────────────────────────────────────────┐
        │   7. Human-in-the-loop Review           │
        │   - 사용자 검토 및 수정                  │
        │   - 최종본 정리                          │
        └─────────────────────────────────────────┘
```

## 📁 프로젝트 구조

```
CareerBot/
├── README.md                      # 프로젝트 설명서
├── requirements.txt               # Python 패키지 의존성
├── .env.example                  # 환경 변수 예시
├── config.yaml                   # 설정 파일
│
├── src/                          # 소스 코드
│   ├── __init__.py
│   │
│   ├── ingestion/                # 데이터 수집 모듈
│   │   ├── __init__.py
│   │   ├── resume_parser.py      # 이력서 파서 통합 인터페이스
│   │   ├── notion_client.py      # Notion API 클라이언트
│   │   └── pdf_parser.py         # PDF 파서
│   │
│   ├── extraction/               # 키워드 추출 모듈
│   │   ├── __init__.py
│   │   ├── keyword_extractor.py  # 키워드 추출 엔진
│   │   └── normalizer.py         # 동의어 정규화
│   │
│   ├── scraper/                  # RPA 스크래퍼 모듈
│   │   ├── __init__.py
│   │   ├── base_scraper.py       # 기본 스크래퍼 클래스
│   │   ├── jobkorea_scraper.py   # 직행 스크래퍼
│   │   └── wanted_scraper.py    # 원티드 스크래퍼
│   │
│   ├── matching/                 # 매칭 엔진 모듈
│   │   ├── __init__.py
│   │   ├── matcher.py            # 매칭 알고리즘
│   │   └── scorer.py             # 점수 계산기
│   │
│   ├── recommendation/           # 추천 모듈
│   │   ├── __init__.py
│   │   └── recommender.py        # 추천 로직
│   │
│   ├── generator/                # 자소서 생성 모듈
│   │   ├── __init__.py
│   │   └── chatgpt_rpa.py        # ChatGPT RPA 자동화
│   │
│   ├── review/                   # 검토 모듈
│   │   ├── __init__.py
│   │   └── reviewer.py           # 사용자 검토 인터페이스
│   │
│   ├── utils/                    # 유틸리티 모듈
│   │   ├── __init__.py
│   │   ├── database.py           # SQLite 데이터베이스
│   │   └── logger.py             # 로깅 설정
│   │
│   └── main.py                   # 메인 실행 스크립트
│
├── data/                         # 데이터 저장소
│   ├── resumes/                  # 이력서 데이터
│   ├── job_postings/             # 채용 공고 데이터
│   ├── cover_letters/            # 자소서 초안/최종본
│   └── database/                 # SQLite DB 파일
│
├── config/                       # 설정 파일
│   ├── synonyms.json             # 동의어 사전
│   └── stopwords.txt             # 불용어 목록
│
├── tests/                        # 테스트 코드
│   ├── __init__.py
│   ├── test_extraction.py
│   ├── test_matching.py
│   └── test_scraper.py
│
└── docs/                         # 문서
    ├── architecture.md           # 아키텍처 상세 설명
    ├── rpa_sequence.md           # RPA 시퀀스 다이어그램
    └── api_reference.md          # API 참조 문서
```

## 🔄 데이터 흐름 다이어그램

### 전체 데이터 흐름

```
[이력서 입력]
    │
    ├─→ [선택: Notion 링크 또는 PDF 업로드]
    │
    ├─→ [Notion API] ─→ [Notion Parser] ─┐
    │                                      │
    └─→ [PDF 파일] ─→ [PDF Parser] ──────┼─→ [Resume Parser] ─→ [키워드 추출]
                                          │                              │
                                          │                              ├─→ industry_keywords[]
                                          │                              ├─→ job_keywords[]
                                          │                              └─→ skill_keywords[]
    │
[직행/원티드 사이트]
    │
    ├─→ [RPA Browser] ─→ [Scraper] ─→ [Job Posting Parser]
    │                                      │
    │                                      └─→ [Job DB 저장]
    │
[매칭 엔진]
    │
    ├─→ [Resume Vector] + [JD Vector] ─→ [Cosine Similarity]
    │                                          │
    │                                          └─→ matching_score (0-100)
    │
[추천 시스템]
    │
    ├─→ [필터링] (status=OPEN, score≥70) ─→ [정렬] ─→ [상위 N개]
    │
[자소서 생성]
    │
    ├─→ [ChatGPT RPA] ─→ [프롬프트 생성] ─→ [자동 입력] ─→ [결과 추출]
    │                                                          │
    │                                                          └─→ [초안 저장]
    │
[사용자 검토]
    │
    └─→ [수정] ─→ [최종본 저장]
```

## 🛠️ 기술 스택

- **Python 3.9+**
- **RPA**: Playwright / Selenium
- **데이터 처리**: pandas, numpy
- **NLP/ML**: scikit-learn, nltk
- **API**: requests, notion-client
- **PDF 처리**: PyPDF2, pdfplumber
- **UI (선택)**: streamlit
- **데이터베이스**: sqlite3

## 📦 설치 방법

### 자동 설치 (권장)

**macOS/Linux:**
```bash
# 저장소 클론
git clone https://github.com/sde0110/FitFinder-Python.git
cd FitFinder-Python

# 가상환경 자동 설정 및 패키지 설치
./setup.sh

# 실행 (가상환경 자동 활성화)
./run.sh
```

**Windows:**
```cmd
REM 저장소 클론
git clone https://github.com/sde0110/FitFinder-Python.git
cd FitFinder-Python

REM 가상환경 자동 설정 및 패키지 설치
setup.bat

REM 실행 (가상환경 자동 활성화)
run.bat
```

### 수동 설치

```bash
# 저장소 클론
git clone https://github.com/sde0110/FitFinder-Python.git
cd FitFinder-Python

# 가상환경 생성
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 패키지 설치
pip install -r requirements.txt

# Playwright 브라우저 설치 (선택사항)
playwright install chromium

# 환경 변수 설정
cp .env.example .env
# .env 파일에 Notion API 키 등 설정
```

## ⚙️ 설정

### 1. Notion API 설정
- Notion Integration 생성
- API 키를 `.env`에 설정

### 2. RPA 브라우저 설정
- Playwright 브라우저 설치: `playwright install`

### 3. ChatGPT 접속 설정
- `.env`에 ChatGPT 계정 정보 설정 (선택사항)

## 🚀 사용 방법

```bash
# 전체 프로세스 실행
python src/main.py

# 특정 모듈만 실행
python src/main.py --module scraper
python src/main.py --module matching
python src/main.py --module generator
```

## 📊 주요 기능

1. **이력서 수집**: Notion에서 이력서 데이터 자동 수집
2. **키워드 추출**: 산업/직무/기술 키워드 자동 추출 및 정규화
3. **채용 공고 수집**: RPA를 통한 직행/원티드 채용 공고 자동 수집
4. **매칭률 계산**: Cosine Similarity 기반 매칭 점수 계산
5. **공고 추천**: 진행중 공고 중 매칭률 상위 공고 추천
6. **자소서 생성**: ChatGPT 웹 UI RPA를 통한 자소서 초안 자동 생성
7. **검토 및 정리**: 사용자 검토 후 최종본 정리

## 🔒 보안 및 주의사항

- Notion API 키는 절대 공개하지 마세요
- ChatGPT 계정 정보는 안전하게 관리하세요
- RPA 스크래핑 시 사이트 이용약관을 준수하세요
- 과도한 요청으로 인한 IP 차단을 방지하기 위해 적절한 딜레이를 설정하세요

## 📝 라이선스

MIT License

## 📚 추가 문서

- [빠른 시작 가이드](QUICKSTART.md)
- [Git 설정 가이드](GIT_SETUP.md)
- [아키텍처 상세 설명](docs/architecture.md)

## 👤 작성자

Shin Dong-Eun (sde0110@naver.com)

## 🔗 레포지토리

GitHub: [https://github.com/sde0110/FitFinder-Python](https://github.com/sde0110/FitFinder-Python)


