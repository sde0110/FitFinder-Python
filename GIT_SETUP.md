# Git 레포지토리 설정 가이드

이 문서는 CareerBot 프로젝트를 GitHub 레포지토리에 연결하는 방법을 안내합니다.

## 초기 설정

### 1. Git 초기화 및 원격 저장소 연결

```bash
cd /Users/shindongeun/Documents/CodingFolder/CareerBot

# Git 초기화 (이미 되어있다면 생략)
git init

# 원격 저장소 추가
git remote add origin https://github.com/sde0110/FitFinder-Python.git

# 원격 저장소 확인
git remote -v
```

### 2. 파일 추가 및 커밋

```bash
# 모든 파일 추가
git add .

# 커밋
git commit -m "Initial commit: CareerBot 프로젝트 구조 및 이력서 입력 기능 구현

- Notion 링크 및 PDF 파일 업로드 지원
- 이력서 파서 모듈 구현
- 가상환경 자동 설정 스크립트 추가
- 프로젝트 구조 및 문서화"

# 브랜치 이름 설정 (필요한 경우)
git branch -M main
```

### 3. GitHub에 푸시

```bash
# 첫 푸시
git push -u origin main

# 이후 변경사항 푸시
git add .
git commit -m "커밋 메시지"
git push
```

## 주의사항

- `.env` 파일은 `.gitignore`에 포함되어 있어 커밋되지 않습니다.
- 개인 정보가 포함된 PDF 파일도 커밋되지 않도록 설정되어 있습니다.
- `venv/` 폴더는 가상환경이므로 커밋하지 않습니다.

## 문제 해결

### 원격 저장소가 이미 존재하는 경우

```bash
# 기존 원격 저장소 제거
git remote remove origin

# 새 원격 저장소 추가
git remote add origin https://github.com/sde0110/FitFinder-Python.git

# 강제 푸시 (주의: 기존 내용 덮어씀)
git push -u origin main --force
```

### 충돌 해결

```bash
# 원격 저장소의 변경사항 가져오기
git fetch origin

# 병합
git merge origin/main

# 또는 리베이스
git rebase origin/main
```

