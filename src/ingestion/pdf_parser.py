"""
PDF 이력서 파서
PDF 파일에서 이력서 정보를 추출하는 모듈
"""
import os
import re
from typing import Dict, List, Optional
import pdfplumber
import PyPDF2
from .resume_parser import ResumeParser


class PDFParser(ResumeParser):
    """PDF 파일에서 이력서 정보를 추출하는 파서"""
    
    def __init__(self):
        """PDF 파서 초기화"""
        self.supported_formats = ['.pdf']
    
    def parse(self, pdf_path: str) -> Dict:
        """
        PDF 파일을 파싱하여 이력서 데이터 추출
        
        Args:
            pdf_path: PDF 파일 경로
            
        Returns:
            구조화된 이력서 데이터 딕셔너리
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF 파일을 찾을 수 없습니다: {pdf_path}")
        
        if not pdf_path.lower().endswith('.pdf'):
            raise ValueError(f"PDF 파일이 아닙니다: {pdf_path}")
        
        # 텍스트 추출 (pdfplumber 우선 사용)
        raw_text = self._extract_text(pdf_path)
        
        # 구조화된 데이터 추출
        parsed_data = self._parse_text(raw_text)
        parsed_data["raw_text"] = raw_text
        parsed_data["source_type"] = "pdf"
        parsed_data["source_path"] = pdf_path
        
        # 정규화된 데이터 반환
        return self.normalize_resume_data(parsed_data)
    
    def _extract_text(self, pdf_path: str) -> str:
        """
        PDF에서 텍스트 추출
        
        Args:
            pdf_path: PDF 파일 경로
            
        Returns:
            추출된 텍스트
        """
        text_parts = []
        
        # pdfplumber로 먼저 시도 (더 정확한 텍스트 추출)
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
        except Exception as e:
            print(f"pdfplumber 추출 실패, PyPDF2로 재시도: {e}")
            
            # PyPDF2로 폴백
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text = page.extract_text()
                        if text:
                            text_parts.append(text)
            except Exception as e:
                raise ValueError(f"PDF 텍스트 추출 실패: {e}")
        
        return "\n".join(text_parts)
    
    def _parse_text(self, text: str) -> Dict:
        """
        추출된 텍스트를 구조화된 데이터로 파싱
        
        Args:
            text: 추출된 텍스트
            
        Returns:
            파싱된 데이터 딕셔너리
        """
        lines = text.split('\n')
        
        # 기본 정보 추출
        basic_info = self._extract_basic_info(text, lines)
        
        # 프로젝트 경험 추출
        projects = self._extract_projects(text, lines)
        
        # 경력 사항 추출
        experiences = self._extract_experiences(text, lines)
        
        # 기술 스택 추출
        skills = self._extract_skills(text, lines)
        
        # 키워드 추출 (초기 추출, 이후 키워드 추출 모듈에서 정제)
        industry_keywords = self._extract_industry_keywords(text)
        job_keywords = self._extract_job_keywords(text)
        skill_keywords = skills.copy() if skills else []
        
        return {
            "name": basic_info.get("name", ""),
            "email": basic_info.get("email", ""),
            "phone": basic_info.get("phone", ""),
            "career_years": basic_info.get("career_years", 0),
            "education": basic_info.get("education", []),
            "projects": projects,
            "experiences": experiences,
            "skills": skills,
            "industry_keywords": industry_keywords,
            "job_keywords": job_keywords,
            "skill_keywords": skill_keywords,
        }
    
    def _extract_basic_info(self, text: str, lines: List[str]) -> Dict:
        """기본 정보 추출"""
        basic_info = {}
        
        # 이름 추출 (보통 첫 줄 또는 "이름" 키워드 뒤)
        name_patterns = [
            r'이름[:\s]*([가-힣\s]+)',
            r'성명[:\s]*([가-힣\s]+)',
            r'Name[:\s]*([A-Za-z\s]+)',
        ]
        for pattern in name_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                basic_info["name"] = match.group(1).strip()
                break
        
        if not basic_info.get("name") and lines:
            # 첫 줄이 이름일 가능성
            first_line = lines[0].strip()
            if len(first_line) <= 10 and not '@' in first_line:
                basic_info["name"] = first_line
        
        # 이메일 추출
        email_pattern = r'[\w\.-]+@[\w\.-]+\.\w+'
        email_match = re.search(email_pattern, text)
        if email_match:
            basic_info["email"] = email_match.group(0)
        
        # 전화번호 추출
        phone_patterns = [
            r'010-\d{4}-\d{4}',
            r'010\d{8}',
            r'\(\d{2,3}\)\s?\d{3,4}-\d{4}',
        ]
        for pattern in phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                basic_info["phone"] = phone_match.group(0)
                break
        
        # 경력 연수 추출
        career_patterns = [
            r'경력[:\s]*(\d+)',
            r'(\d+)\s*년\s*경력',
            r'Career[:\s]*(\d+)',
        ]
        for pattern in career_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                basic_info["career_years"] = int(match.group(1))
                break
        
        # 학력 추출
        education = []
        edu_keywords = ['학력', 'Education', '대학교', '대학원']
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in edu_keywords):
                # 다음 몇 줄을 학력 정보로 추출
                for j in range(i, min(i+5, len(lines))):
                    edu_line = lines[j].strip()
                    if edu_line and len(edu_line) > 3:
                        education.append(edu_line)
                break
        
        basic_info["education"] = education
        
        return basic_info
    
    def _extract_projects(self, text: str, lines: List[str]) -> List[Dict]:
        """프로젝트 경험 추출"""
        projects = []
        
        # 프로젝트 섹션 찾기
        project_keywords = ['프로젝트', 'Project', '개발 프로젝트', '주요 프로젝트']
        project_start_idx = None
        
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in project_keywords):
                project_start_idx = i
                break
        
        if project_start_idx is None:
            return projects
        
        # 프로젝트 정보 추출
        current_project = {}
        for i in range(project_start_idx + 1, min(project_start_idx + 50, len(lines))):
            line = lines[i].strip()
            
            if not line:
                if current_project:
                    projects.append(current_project)
                    current_project = {}
                continue
            
            # 프로젝트명 패턴
            if re.match(r'^[가-힣A-Za-z0-9\s]+$', line) and len(line) < 50:
                if current_project:
                    projects.append(current_project)
                current_project = {
                    "name": line,
                    "description": "",
                    "technologies": []
                }
            elif current_project:
                # 기술 스택 추출
                tech_keywords = ['Python', 'Java', 'JavaScript', 'React', 'Django', 'Spring', 
                               'AWS', 'Docker', 'Kubernetes', 'MySQL', 'PostgreSQL', 'MongoDB']
                found_techs = [tech for tech in tech_keywords if tech in line]
                if found_techs:
                    current_project["technologies"].extend(found_techs)
                else:
                    current_project["description"] += " " + line
        
        if current_project:
            projects.append(current_project)
        
        return projects[:10]  # 최대 10개 프로젝트만
    
    def _extract_experiences(self, text: str, lines: List[str]) -> List[Dict]:
        """경력 사항 추출"""
        experiences = []
        
        # 경력 섹션 찾기
        experience_keywords = ['경력', 'Career', 'Work Experience', '근무 경력']
        exp_start_idx = None
        
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in experience_keywords):
                exp_start_idx = i
                break
        
        if exp_start_idx is None:
            return experiences
        
        # 경력 정보 추출
        current_exp = {}
        for i in range(exp_start_idx + 1, min(exp_start_idx + 50, len(lines))):
            line = lines[i].strip()
            
            if not line:
                if current_exp:
                    experiences.append(current_exp)
                    current_exp = {}
                continue
            
            # 회사명 및 직책 패턴
            company_pattern = r'([가-힣A-Za-z0-9\s&]+)\s*[-–]\s*([가-힣A-Za-z\s]+)'
            match = re.search(company_pattern, line)
            if match:
                if current_exp:
                    experiences.append(current_exp)
                current_exp = {
                    "company": match.group(1).strip(),
                    "position": match.group(2).strip(),
                    "description": ""
                }
            elif current_exp:
                current_exp["description"] += " " + line
        
        if current_exp:
            experiences.append(current_exp)
        
        return experiences[:10]  # 최대 10개 경력만
    
    def _extract_skills(self, text: str, lines: List[str]) -> List[str]:
        """기술 스택 추출"""
        skills = []
        
        # 기술 스택 섹션 찾기
        skill_keywords = ['기술', 'Skill', 'Tech Stack', '기술 스택', '보유 기술']
        skill_start_idx = None
        
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in skill_keywords):
                skill_start_idx = i
                break
        
        if skill_start_idx is None:
            # 전체 텍스트에서 기술 키워드 검색
            tech_keywords = [
                'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'Go', 'Rust',
                'React', 'Vue', 'Angular', 'Node.js', 'Django', 'Flask', 'Spring', 'Express',
                'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'Jenkins', 'Git',
                'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'Elasticsearch',
                'TensorFlow', 'PyTorch', 'Pandas', 'NumPy', 'Scikit-learn'
            ]
            for keyword in tech_keywords:
                if keyword in text:
                    skills.append(keyword)
            return list(set(skills))
        
        # 기술 스택 섹션에서 추출
        for i in range(skill_start_idx + 1, min(skill_start_idx + 20, len(lines))):
            line = lines[i].strip()
            if not line:
                break
            
            # 쉼표나 슬래시로 구분된 기술들
            techs = re.split(r'[,/·\s]+', line)
            for tech in techs:
                tech = tech.strip()
                if tech and len(tech) > 1:
                    skills.append(tech)
        
        return list(set(skills))[:30]  # 중복 제거 후 최대 30개
    
    def _extract_industry_keywords(self, text: str) -> List[str]:
        """산업 키워드 추출"""
        industry_keywords = [
            '금융', '은행', '보험', '증권', '핀테크',
            '의료', '헬스케어', '바이오',
            '교육', '에듀테크',
            '전자상거래', '이커머스', '오픈마켓',
            '게임', '엔터테인먼트',
            '제조', '자동차', '반도체',
            '부동산', '건설',
            '물류', '유통',
            '미디어', '광고',
            '스타트업', 'IT', '소프트웨어', 'SaaS'
        ]
        
        found_keywords = []
        for keyword in industry_keywords:
            if keyword in text:
                found_keywords.append(keyword)
        
        return found_keywords
    
    def _extract_job_keywords(self, text: str) -> List[str]:
        """직무 키워드 추출"""
        job_keywords = [
            '개발자', '프로그래머', '엔지니어',
            '백엔드', '프론트엔드', '풀스택',
            '데이터', '분석', '사이언티스트',
            'AI', '머신러닝', '딥러닝',
            '데브옵스', '인프라',
            'QA', '테스터',
            'PM', '프로덕트', '기획',
            '디자이너', 'UI', 'UX'
        ]
        
        found_keywords = []
        for keyword in job_keywords:
            if keyword in text:
                found_keywords.append(keyword)
        
        return found_keywords

