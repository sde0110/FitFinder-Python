"""
CareerBot 메인 실행 스크립트
이력서 입력 방식 선택 및 전체 파이프라인 실행
"""
import argparse
import sys
import os
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.ingestion.resume_parser import ResumeParserFactory


def get_resume_input():
    """
    사용자로부터 이력서 입력 방식 선택 및 소스 입력 받기
    
    Returns:
        tuple: (source_type, source) - 소스 타입과 소스 경로/URL
    """
    print("\n" + "="*60)
    print("📝 이력서 입력 방식 선택")
    print("="*60)
    print("1. Notion 링크")
    print("2. PDF 파일 업로드")
    print("="*60)
    
    while True:
        choice = input("\n선택하세요 (1 또는 2): ").strip()
        
        if choice == "1":
            notion_url = input("\nNotion 페이지 URL 또는 페이지 ID를 입력하세요: ").strip()
            if not notion_url:
                print("❌ URL을 입력해주세요.")
                continue
            return "notion", notion_url
        
        elif choice == "2":
            pdf_path = input("\nPDF 파일 경로를 입력하세요: ").strip()
            if not pdf_path:
                print("❌ 파일 경로를 입력해주세요.")
                continue
            
            # 경로 정규화
            pdf_path = os.path.expanduser(pdf_path)
            if not os.path.exists(pdf_path):
                print(f"❌ 파일을 찾을 수 없습니다: {pdf_path}")
                continue
            
            if not pdf_path.lower().endswith('.pdf'):
                print("❌ PDF 파일만 지원합니다.")
                continue
            
            return "pdf", pdf_path
        
        else:
            print("❌ 1 또는 2를 입력해주세요.")


def main():
    """메인 실행 함수"""
    parser = argparse.ArgumentParser(description="CareerBot - 개인 맞춤형 취업 도우미 RPA 봇")
    parser.add_argument(
        "--module",
        choices=["ingestion", "scraper", "matching", "recommendation", "generator"],
        help="실행할 모듈 선택"
    )
    parser.add_argument(
        "--source-type",
        choices=["notion", "pdf"],
        help="이력서 소스 타입 (notion 또는 pdf)"
    )
    parser.add_argument(
        "--source",
        help="이력서 소스 (Notion URL 또는 PDF 파일 경로)"
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="자동 모드 (대화형 입력 없이 실행)"
    )
    
    args = parser.parse_args()
    
    # 이력서 입력 처리
    if args.source_type and args.source:
        source_type = args.source_type
        source = args.source
    elif args.auto:
        print("❌ 자동 모드에서는 --source-type과 --source를 모두 지정해야 합니다.")
        sys.exit(1)
    else:
        # 대화형 입력
        source_type, source = get_resume_input()
    
    print(f"\n✅ 선택된 소스 타입: {source_type}")
    print(f"✅ 소스: {source}\n")
    
    # 파서 생성 및 실행
    try:
        parser_factory = ResumeParserFactory()
        resume_parser = parser_factory.create_parser(source_type)
        
        print("🔄 이력서 파싱 중...")
        resume_data = resume_parser.parse(source)
        
        print("\n✅ 이력서 파싱 완료!")
        print(f"   - 이름: {resume_data.get('basic_info', {}).get('name', 'N/A')}")
        print(f"   - 프로젝트 수: {len(resume_data.get('projects', []))}")
        print(f"   - 기술 스택 수: {len(resume_data.get('skills', []))}")
        print(f"   - 경력 사항 수: {len(resume_data.get('experiences', []))}")
        
        # 데이터 저장 (향후 구현)
        # TODO: 데이터베이스에 저장
        
        # 다음 단계로 진행
        if args.module == "ingestion":
            print("\n✅ 이력서 수집 완료!")
            return
        
        # 전체 파이프라인 실행 (향후 구현)
        print("\n⚠️  다음 단계는 아직 구현 중입니다.")
        print("   - 키워드 추출")
        print("   - 채용 공고 수집")
        print("   - 매칭률 계산")
        print("   - 추천 공고")
        print("   - 자소서 생성")
        
    except Exception as e:
        print(f"\n❌ 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

