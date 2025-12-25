"""
Notion API 클라이언트
Notion에서 이력서 데이터를 추출하는 모듈
"""
import os
from typing import Dict, List, Optional
from notion_client import Client
from .resume_parser import ResumeParser


class NotionClient(ResumeParser):
    """Notion API를 사용하여 이력서 데이터를 추출하는 클라이언트"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Notion 클라이언트 초기화
        
        Args:
            api_key: Notion API 키 (없으면 환경 변수에서 로드)
        """
        self.api_key = api_key or os.getenv("NOTION_API_KEY")
        if not self.api_key:
            raise ValueError("Notion API 키가 설정되지 않았습니다. 환경 변수 NOTION_API_KEY를 설정하거나 인자로 전달하세요.")
        
        self.client = Client(auth=self.api_key)
    
    def parse(self, notion_url: str) -> Dict:
        """
        Notion 페이지/데이터베이스에서 이력서 데이터 추출
        
        Args:
            notion_url: Notion 페이지 URL 또는 페이지 ID
            
        Returns:
            구조화된 이력서 데이터 딕셔너리
        """
        # URL에서 페이지 ID 추출
        page_id = self._extract_page_id(notion_url)
        
        # 페이지 데이터 가져오기
        page_data = self.client.pages.retrieve(page_id)
        
        # 페이지 블록 가져오기
        blocks = self.client.blocks.children.list(page_id)
        
        # 텍스트 추출
        raw_text = self._extract_text_from_blocks(blocks["results"])
        
        # 구조화된 데이터 파싱
        parsed_data = self._parse_notion_data(page_data, blocks["results"], raw_text)
        parsed_data["raw_text"] = raw_text
        parsed_data["source_type"] = "notion"
        parsed_data["notion_page_id"] = page_id
        
        # 정규화된 데이터 반환
        return self.normalize_resume_data(parsed_data)
    
    def _extract_page_id(self, notion_url: str) -> str:
        """
        Notion URL에서 페이지 ID 추출
        
        Args:
            notion_url: Notion 페이지 URL
            
        Returns:
            페이지 ID (UUID 형식)
        """
        # URL 형식: https://www.notion.so/Page-Title-{page_id}
        # 또는 page_id만 전달된 경우
        
        if len(notion_url) == 36 and notion_url.count('-') == 4:
            # 이미 UUID 형식인 경우
            return notion_url.replace('-', '')
        
        # URL에서 ID 추출
        parts = notion_url.split('/')
        last_part = parts[-1]
        
        # 마지막 부분에서 UUID 추출
        if '-' in last_part:
            page_id = last_part.split('-')[-1]
        else:
            page_id = last_part
        
        # 하이픈 제거
        return page_id.replace('-', '')
    
    def _extract_text_from_blocks(self, blocks: List[Dict]) -> str:
        """
        Notion 블록에서 텍스트 추출
        
        Args:
            blocks: Notion 블록 리스트
            
        Returns:
            추출된 텍스트
        """
        text_parts = []
        
        for block in blocks:
            block_type = block.get("type")
            
            if block_type == "paragraph":
                rich_text = block.get("paragraph", {}).get("rich_text", [])
                text = "".join([rt.get("plain_text", "") for rt in rich_text])
                if text:
                    text_parts.append(text)
            
            elif block_type == "heading_1":
                rich_text = block.get("heading_1", {}).get("rich_text", [])
                text = "".join([rt.get("plain_text", "") for rt in rich_text])
                if text:
                    text_parts.append(f"# {text}")
            
            elif block_type == "heading_2":
                rich_text = block.get("heading_2", {}).get("rich_text", [])
                text = "".join([rt.get("plain_text", "") for rt in rich_text])
                if text:
                    text_parts.append(f"## {text}")
            
            elif block_type == "heading_3":
                rich_text = block.get("heading_3", {}).get("rich_text", [])
                text = "".join([rt.get("plain_text", "") for rt in rich_text])
                if text:
                    text_parts.append(f"### {text}")
            
            elif block_type == "bulleted_list_item":
                rich_text = block.get("bulleted_list_item", {}).get("rich_text", [])
                text = "".join([rt.get("plain_text", "") for rt in rich_text])
                if text:
                    text_parts.append(f"- {text}")
            
            elif block_type == "numbered_list_item":
                rich_text = block.get("numbered_list_item", {}).get("rich_text", [])
                text = "".join([rt.get("plain_text", "") for rt in rich_text])
                if text:
                    text_parts.append(f"1. {text}")
        
        return "\n".join(text_parts)
    
    def _parse_notion_data(self, page_data: Dict, blocks: List[Dict], raw_text: str) -> Dict:
        """
        Notion 데이터를 구조화된 형식으로 파싱
        
        Args:
            page_data: Notion 페이지 메타데이터
            blocks: Notion 블록 리스트
            raw_text: 추출된 원문 텍스트
            
        Returns:
            파싱된 데이터 딕셔너리
        """
        # 페이지 속성에서 기본 정보 추출
        properties = page_data.get("properties", {})
        
        basic_info = {}
        if "이름" in properties or "Name" in properties:
            name_prop = properties.get("이름") or properties.get("Name")
            if name_prop:
                basic_info["name"] = self._get_property_value(name_prop)
        
        if "이메일" in properties or "Email" in properties:
            email_prop = properties.get("이메일") or properties.get("Email")
            if email_prop:
                basic_info["email"] = self._get_property_value(email_prop)
        
        if "전화번호" in properties or "Phone" in properties:
            phone_prop = properties.get("전화번호") or properties.get("Phone")
            if phone_prop:
                basic_info["phone"] = self._get_property_value(phone_prop)
        
        # 블록에서 구조화된 정보 추출
        projects = self._extract_projects_from_blocks(blocks)
        experiences = self._extract_experiences_from_blocks(blocks)
        skills = self._extract_skills_from_blocks(blocks)
        
        # 키워드 추출 (초기 추출, 이후 키워드 추출 모듈에서 정제)
        industry_keywords = []
        job_keywords = []
        skill_keywords = skills.copy() if skills else []
        
        return {
            "name": basic_info.get("name", ""),
            "email": basic_info.get("email", ""),
            "phone": basic_info.get("phone", ""),
            "career_years": 0,  # Notion에서 계산 필요
            "education": [],
            "projects": projects,
            "experiences": experiences,
            "skills": skills,
            "industry_keywords": industry_keywords,
            "job_keywords": job_keywords,
            "skill_keywords": skill_keywords,
        }
    
    def _get_property_value(self, prop: Dict) -> str:
        """Notion 속성에서 값 추출"""
        prop_type = prop.get("type")
        
        if prop_type == "title":
            return "".join([rt.get("plain_text", "") for rt in prop.get("title", [])])
        elif prop_type == "rich_text":
            return "".join([rt.get("plain_text", "") for rt in prop.get("rich_text", [])])
        elif prop_type == "email":
            return prop.get("email", "")
        elif prop_type == "phone_number":
            return prop.get("phone_number", "")
        elif prop_type == "number":
            return str(prop.get("number", ""))
        else:
            return ""
    
    def _extract_projects_from_blocks(self, blocks: List[Dict]) -> List[Dict]:
        """블록에서 프로젝트 정보 추출"""
        projects = []
        current_project = None
        
        for block in blocks:
            block_type = block.get("type")
            
            if block_type in ["heading_1", "heading_2", "heading_3"]:
                rich_text = block.get(block_type, {}).get("rich_text", [])
                title = "".join([rt.get("plain_text", "") for rt in rich_text])
                
                if "프로젝트" in title or "Project" in title:
                    if current_project:
                        projects.append(current_project)
                    current_project = {"name": title, "description": "", "technologies": []}
            
            elif current_project and block_type == "paragraph":
                rich_text = block.get("paragraph", {}).get("rich_text", [])
                text = "".join([rt.get("plain_text", "") for rt in rich_text])
                current_project["description"] += " " + text
        
        if current_project:
            projects.append(current_project)
        
        return projects
    
    def _extract_experiences_from_blocks(self, blocks: List[Dict]) -> List[Dict]:
        """블록에서 경력 정보 추출"""
        experiences = []
        current_exp = None
        
        for block in blocks:
            block_type = block.get("type")
            
            if block_type in ["heading_1", "heading_2", "heading_3"]:
                rich_text = block.get(block_type, {}).get("rich_text", [])
                title = "".join([rt.get("plain_text", "") for rt in rich_text])
                
                if "경력" in title or "Career" in title or "Experience" in title:
                    if current_exp:
                        experiences.append(current_exp)
                    # 회사명과 직책 추출 시도
                    parts = title.split(" - ")
                    current_exp = {
                        "company": parts[0] if len(parts) > 0 else title,
                        "position": parts[1] if len(parts) > 1 else "",
                        "description": ""
                    }
            
            elif current_exp and block_type == "paragraph":
                rich_text = block.get("paragraph", {}).get("rich_text", [])
                text = "".join([rt.get("plain_text", "") for rt in rich_text])
                current_exp["description"] += " " + text
        
        if current_exp:
            experiences.append(current_exp)
        
        return experiences
    
    def _extract_skills_from_blocks(self, blocks: List[Dict]) -> List[str]:
        """블록에서 기술 스택 추출"""
        skills = []
        in_skills_section = False
        
        for block in blocks:
            block_type = block.get("type")
            
            if block_type in ["heading_1", "heading_2", "heading_3"]:
                rich_text = block.get(block_type, {}).get("rich_text", [])
                title = "".join([rt.get("plain_text", "") for rt in rich_text])
                
                if "기술" in title or "Skill" in title or "Tech" in title:
                    in_skills_section = True
                else:
                    in_skills_section = False
            
            elif in_skills_section and block_type == "bulleted_list_item":
                rich_text = block.get("bulleted_list_item", {}).get("rich_text", [])
                text = "".join([rt.get("plain_text", "") for rt in rich_text])
                if text:
                    skills.append(text.strip())
        
        return skills

