"""
이력서 입력 예제
Notion 링크 또는 PDF 파일을 사용한 이력서 입력 방법 예시
"""
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.ingestion.resume_parser import ResumeParserFactory


def example_notion_input():
    """Notion 링크를 사용한 이력서 입력 예제"""
    print("=" * 60)
    print("예제 1: Notion 링크를 통한 이력서 입력")
    print("=" * 60)
    
    # Notion 페이지 URL 또는 페이지 ID
    notion_url = "https://www.notion.so/your-page-title-abc123def456"
    # 또는 페이지 ID만: "abc123def456"
    
    try:
        parser = ResumeParserFactory.create_parser("notion")
        resume_data = parser.parse(notion_url)
        
        print("\n✅ 파싱 성공!")
        print(f"이름: {resume_data['basic_info']['name']}")
        print(f"프로젝트 수: {len(resume_data['projects'])}")
        print(f"기술 스택 수: {len(resume_data['skills'])}")
        
        return resume_data
    except Exception as e:
        print(f"❌ 오류: {e}")
        return None


def example_pdf_input():
    """PDF 파일을 사용한 이력서 입력 예제"""
    print("\n" + "=" * 60)
    print("예제 2: PDF 파일을 통한 이력서 입력")
    print("=" * 60)
    
    # PDF 파일 경로
    pdf_path = "/path/to/your/resume.pdf"
    
    try:
        parser = ResumeParserFactory.create_parser("pdf")
        resume_data = parser.parse(pdf_path)
        
        print("\n✅ 파싱 성공!")
        print(f"이름: {resume_data['basic_info']['name']}")
        print(f"이메일: {resume_data['basic_info']['email']}")
        print(f"프로젝트 수: {len(resume_data['projects'])}")
        print(f"기술 스택 수: {len(resume_data['skills'])}")
        
        return resume_data
    except Exception as e:
        print(f"❌ 오류: {e}")
        return None


def example_auto_detect():
    """소스 타입 자동 감지 예제"""
    print("\n" + "=" * 60)
    print("예제 3: 소스 타입 자동 감지")
    print("=" * 60)
    
    # 다양한 소스 예시
    sources = [
        "https://www.notion.so/my-resume-abc123",
        "/Users/user/resume.pdf",
    ]
    
    factory = ResumeParserFactory()
    
    for source in sources:
        try:
            source_type = factory.detect_source_type(source)
            print(f"\n소스: {source}")
            print(f"감지된 타입: {source_type}")
            
            parser = factory.create_parser(source_type)
            resume_data = parser.parse(source)
            print(f"✅ 파싱 성공! (이름: {resume_data['basic_info']['name']})")
        except Exception as e:
            print(f"❌ 오류: {e}")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("CareerBot 이력서 입력 예제")
    print("=" * 60)
    
    # 예제 실행 (실제 사용 시 주석 해제)
    # example_notion_input()
    # example_pdf_input()
    # example_auto_detect()
    
    print("\n💡 실제 사용하려면 위 함수들의 주석을 해제하고")
    print("   적절한 값으로 수정하세요.")

