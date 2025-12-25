"""
이력서 파서 통합 인터페이스
Notion과 PDF를 통합하여 처리하는 추상 클래스
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import json
from datetime import datetime


class ResumeParser(ABC):
    """이력서 파서 추상 기본 클래스"""
    
    @abstractmethod
    def parse(self, source: str) -> Dict:
        """
        이력서를 파싱하여 구조화된 데이터로 변환
        
        Args:
            source: 이력서 소스 (Notion URL 또는 PDF 파일 경로)
            
        Returns:
            구조화된 이력서 데이터 딕셔너리
        """
        pass
    
    def normalize_resume_data(self, raw_data: Dict) -> Dict:
        """
        파싱된 원시 데이터를 표준 형식으로 정규화
        
        Args:
            raw_data: 파서에서 추출한 원시 데이터
            
        Returns:
            정규화된 이력서 데이터
        """
        return {
            "basic_info": {
                "name": raw_data.get("name", ""),
                "email": raw_data.get("email", ""),
                "phone": raw_data.get("phone", ""),
                "career_years": raw_data.get("career_years", 0),
                "education": raw_data.get("education", []),
            },
            "projects": raw_data.get("projects", []),
            "skills": raw_data.get("skills", []),
            "experiences": raw_data.get("experiences", []),
            "industry_keywords": raw_data.get("industry_keywords", []),
            "job_keywords": raw_data.get("job_keywords", []),
            "skill_keywords": raw_data.get("skill_keywords", []),
            "raw_text": raw_data.get("raw_text", ""),
            "source_type": raw_data.get("source_type", "unknown"),
            "parsed_at": datetime.now().isoformat()
        }
    
    def extract_text_for_keywords(self, resume_data: Dict) -> str:
        """
        키워드 추출을 위한 텍스트 결합
        
        Args:
            resume_data: 정규화된 이력서 데이터
            
        Returns:
            키워드 추출용 텍스트
        """
        text_parts = []
        
        # 기본 정보
        if resume_data.get("basic_info"):
            basic = resume_data["basic_info"]
            text_parts.append(f"이름: {basic.get('name', '')}")
            text_parts.append(f"경력: {basic.get('career_years', 0)}년")
        
        # 프로젝트 경험
        for project in resume_data.get("projects", []):
            text_parts.append(f"프로젝트: {project.get('name', '')}")
            text_parts.append(project.get("description", ""))
            text_parts.append(", ".join(project.get("technologies", [])))
        
        # 경력 사항
        for exp in resume_data.get("experiences", []):
            text_parts.append(f"{exp.get('company', '')} - {exp.get('position', '')}")
            text_parts.append(exp.get("description", ""))
        
        # 기술 스택
        text_parts.append(", ".join(resume_data.get("skills", [])))
        
        # 원문 텍스트 추가
        if resume_data.get("raw_text"):
            text_parts.append(resume_data["raw_text"])
        
        return "\n".join(text_parts)


class ResumeParserFactory:
    """이력서 파서 팩토리 클래스"""
    
    @staticmethod
    def create_parser(source_type: str) -> ResumeParser:
        """
        소스 타입에 따라 적절한 파서 인스턴스 생성
        
        Args:
            source_type: "notion" 또는 "pdf"
            
        Returns:
            ResumeParser 인스턴스
        """
        if source_type.lower() == "notion":
            from .notion_client import NotionClient
            return NotionClient()
        elif source_type.lower() == "pdf":
            from .pdf_parser import PDFParser
            return PDFParser()
        else:
            raise ValueError(f"지원하지 않는 소스 타입: {source_type}")
    
    @staticmethod
    def detect_source_type(source: str) -> str:
        """
        소스 문자열을 분석하여 타입 자동 감지
        
        Args:
            source: Notion URL 또는 PDF 파일 경로
            
        Returns:
            "notion" 또는 "pdf"
        """
        if source.startswith("http") and ("notion.so" in source or "notion" in source.lower()):
            return "notion"
        elif source.lower().endswith(".pdf"):
            return "pdf"
        else:
            raise ValueError(f"소스 타입을 감지할 수 없습니다: {source}")

