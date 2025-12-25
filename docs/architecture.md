# 🏗️ CareerBot 아키텍처 상세 설명

## 시스템 개요

CareerBot은 7개의 주요 모듈로 구성된 파이프라인 구조의 RPA 시스템입니다.

## 모듈별 상세 설명

### 1. Resume Ingestion

**목적**: Notion 링크 또는 PDF 파일에서 이력서 데이터를 구조화된 형태로 추출

**입력 방식**:
- **Notion**: Notion 페이지 URL 또는 페이지 ID + Notion API Token
- **PDF**: 로컬 PDF 파일 경로

**처리**:
- **Notion 방식**:
  - Notion API를 통한 페이지/데이터베이스 조회
  - 블록 구조에서 텍스트 및 속성 추출
- **PDF 방식**:
  - pdfplumber/PyPDF2를 통한 텍스트 추출
  - 정규표현식 기반 구조화된 정보 파싱
- 공통 파싱 항목:
  - 기본 정보 (이름, 연락처, 경력 등)
  - 프로젝트 경험
  - 기술 스택
  - 경력 사항
  - 희망 산업/직무

**출력**:
```python
{
    "basic_info": {...},
    "projects": [...],
    "skills": [...],
    "industry_keywords": [...],
    "job_keywords": [...],
    "skill_keywords": [...]
}
```

### 2. Keyword Extraction & Normalization

**목적**: 이력서 텍스트에서 의미있는 키워드를 추출하고 정규화

**입력**: 이력서 원문 텍스트

**처리**:
- TF-IDF 기반 키워드 추출
- n-gram (1-3) 분석
- 불용어 제거
- 동의어 정규화 (예: "데이터 분석" → "data analysis")
- 키워드 카테고리 분류:
  - 산업 키워드
  - 직무 키워드
  - 기술 키워드

**출력**:
```python
{
    "resume_vector": {
        "industry": {"키워드": 가중치, ...},
        "job": {"키워드": 가중치, ...},
        "skill": {"키워드": 가중치, ...}
    }
}
```

### 3. Job Posting RPA Scraper

**목적**: 직행, 원티드 사이트에서 채용 공고를 자동 수집

**입력**: 검색 키워드, 필터 조건

**처리**:
- Playwright/Selenium으로 브라우저 자동화
- 사이트 접속 및 검색 수행
- 공고 목록 페이지 순회
- 각 공고 상세 페이지 접근
- 데이터 추출:
  - 기업명
  - 직무명
  - 주요 업무
  - 자격 요건
  - 우대 사항
  - 채용 상태
  - 마감일

**출력**:
```python
[
    {
        "company": "기업명",
        "job_title": "직무명",
        "description": "주요 업무",
        "requirements": "자격 요건",
        "preferences": "우대 사항",
        "status": "OPEN",  # OPEN, CLOSED
        "deadline": "2024-12-31",
        "source": "jobkorea"  # 또는 "wanted"
    }
]
```

**RPA 시퀀스**:
1. 브라우저 실행
2. 사이트 접속
3. 검색어 입력
4. 필터 적용
5. 공고 목록 로드
6. 각 공고 클릭
7. 상세 정보 추출
8. 다음 페이지 이동 (반복)
9. 데이터 저장

### 4. Resume-JD Matching Engine

**목적**: 이력서와 채용 공고의 매칭률 계산

**입력**:
- Resume Vector (키워드 가중치)
- Job Description Vector

**처리**:
- 채용 공고에서도 키워드 추출
- 벡터화 (TF-IDF)
- Cosine Similarity 계산
- 가중치 적용:
  - 직무 키워드: 0.4
  - 기술 키워드: 0.4
  - 산업 키워드: 0.2
- 점수 정규화 (0-100)

**출력**:
```python
{
    "company": "기업명",
    "job_title": "직무명",
    "matching_score": 82.3,
    "breakdown": {
        "job_match": 85.0,
        "skill_match": 80.0,
        "industry_match": 75.0
    }
}
```

### 5. Job Recommendation Logic

**목적**: 사용자에게 최적의 채용 공고 추천

**입력**: 매칭 점수가 계산된 채용 공고 리스트

**처리**:
- 필터링 조건:
  - `status == "OPEN"` (진행중만)
  - `matching_score >= threshold` (기본 70)
- 정렬: 매칭률 내림차순
- 상위 N개 선택 (기본 10개)

**출력**:
```python
[
    {
        "rank": 1,
        "company": "기업명",
        "job_title": "직무명",
        "matching_score": 84.5,
        "url": "공고 URL"
    },
    ...
]
```

### 6. Cover Letter Generator (RPA)

**목적**: ChatGPT 웹 UI를 통해 자소서 초안 자동 생성

**입력**:
- 이력서 요약
- 기업 정보
- 직무 요구사항
- 강조 포인트 3가지

**처리**:
- 프롬프트 템플릿 생성
- ChatGPT 웹 접속 (RPA)
- 프롬프트 자동 입력
- 결과 대기 및 추출
- 기업별 3개 초안 생성

**RPA 시퀀스**:
1. 브라우저 실행
2. ChatGPT 웹 접속 (https://chat.openai.com)
3. 로그인 (필요시)
4. 새 대화 시작
5. 프롬프트 입력
6. 전송 버튼 클릭
7. 응답 대기
8. 결과 텍스트 추출
9. 파일 저장
10. 다음 초안 생성 (반복)

**출력**:
```python
{
    "company": "기업명",
    "job_title": "직무명",
    "drafts": [
        {
            "version": 1,
            "content": "자소서 내용...",
            "created_at": "2024-01-01T12:00:00"
        },
        ...
    ]
}
```

### 7. Human-in-the-loop Review

**목적**: 사용자가 생성된 자소서 초안을 검토하고 수정

**입력**: 자소서 초안

**처리**:
- 초안 표시
- 사용자 수정 포인트 입력:
  - 톤 조정
  - 강조 경험 변경
  - 분량 조정
- 수정사항 반영
- 최종본 저장

**출력**: 최종 자소서 파일

## 데이터 저장 구조

### SQLite 스키마

```sql
-- 이력서 테이블
CREATE TABLE resumes (
    id INTEGER PRIMARY KEY,
    notion_page_id TEXT UNIQUE,
    basic_info JSON,
    keywords JSON,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- 채용 공고 테이블
CREATE TABLE job_postings (
    id INTEGER PRIMARY KEY,
    company TEXT,
    job_title TEXT,
    description TEXT,
    requirements TEXT,
    preferences TEXT,
    status TEXT,
    source TEXT,
    url TEXT,
    scraped_at TIMESTAMP
);

-- 매칭 결과 테이블
CREATE TABLE matches (
    id INTEGER PRIMARY KEY,
    resume_id INTEGER,
    job_posting_id INTEGER,
    matching_score REAL,
    breakdown JSON,
    created_at TIMESTAMP,
    FOREIGN KEY (resume_id) REFERENCES resumes(id),
    FOREIGN KEY (job_posting_id) REFERENCES job_postings(id)
);

-- 자소서 테이블
CREATE TABLE cover_letters (
    id INTEGER PRIMARY KEY,
    match_id INTEGER,
    company TEXT,
    job_title TEXT,
    draft_version INTEGER,
    content TEXT,
    status TEXT,  -- draft, reviewed, final
    created_at TIMESTAMP,
    FOREIGN KEY (match_id) REFERENCES matches(id)
);
```

## 에러 처리 및 재시도 로직

- **API 호출 실패**: 지수 백오프 재시도
- **RPA 실패**: 스크린샷 저장 및 로그 기록
- **데이터 파싱 실패**: 부분 데이터 저장 및 경고
- **브라우저 크래시**: 자동 재시작

## 성능 최적화

- **병렬 처리**: 여러 채용 공고 동시 스크래핑
- **캐싱**: 이미 수집한 공고는 재수집 방지
- **배치 처리**: 대량 데이터 일괄 처리
- **데이터베이스 인덱싱**: 빠른 조회를 위한 인덱스


