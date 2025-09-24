#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
모든 DOCX 파일을 날짜 순서대로 Confluence 페이지로 생성하는 배치 처리 시스템
"""

import os
import re
import temp_universal
import weekly
from datetime import datetime

def get_all_docx_files():
    """
    weekly_file 폴더에서 모든 DOCX 파일을 날짜 순서대로 정렬하여 반환
    
    Returns:
        list: 날짜 순서대로 정렬된 DOCX 파일명 리스트
    """
    weekly_folder = "/Users/1113474/Documents/ai_frontier/weekly_file"
    
    if not os.path.exists(weekly_folder):
        print(f"❌ 폴더를 찾을 수 없습니다: {weekly_folder}")
        return []
    
    # 모든 DOCX 파일 수집
    docx_files = []
    for filename in os.listdir(weekly_folder):
        if filename.endswith('.docx') and 'Weekly' in filename:
            docx_files.append(filename)
    
    # 날짜 순서대로 정렬
    def extract_date_for_sort(filename):
        """파일명에서 날짜를 추출하여 정렬용으로 사용"""
        match = re.search(r'(\d{2})(\d{2})(\d{2})', filename)
        if match:
            # YYMMDD 형식을 YYYYMMDD로 변환 (20XX년으로 가정)
            year = int('20' + match.group(1))
            month = int(match.group(2))
            day = int(match.group(3))
            return (year, month, day)
        return (9999, 12, 31)  # 날짜를 찾을 수 없는 파일은 맨 뒤로
    
    docx_files.sort(key=extract_date_for_sort)
    
    return docx_files

def process_all_documents():
    """
    모든 DOCX 파일을 순차적으로 처리하여 Confluence 페이지 생성
    """
    print("🚀 전체 DOCX 파일 배치 처리 시작")
    print(f"⏰ 실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 80)
    
    # 1. Confluence 설정 로드
    config = weekly.get_confluence_config()
    
    # 설정 검증
    required_keys = ['base_url', 'api_token', 'space_key', 'parent_page_id']
    for key in required_keys:
        if not config[key]:
            print(f"❌ .env 파일에서 {key.upper()} 설정을 찾을 수 없습니다.")
            return
    
    print("✅ 환경 설정 로드 완료")
    print(f"📡 Base URL: {config['base_url']}")
    print(f"🏢 Space Key: {config['space_key']}")
    print(f"👨‍💻 Parent Page ID: {config['parent_page_id']}")
    print("-" * 80)
    
    # 2. 모든 DOCX 파일 가져오기
    docx_files = get_all_docx_files()
    
    if not docx_files:
        print("❌ 처리할 DOCX 파일이 없습니다.")
        return
    
    print(f"📋 발견된 DOCX 파일: {len(docx_files)}개")
    for i, filename in enumerate(docx_files, 1):
        print(f"  {i:2d}. {filename}")
    print("-" * 80)
    
    # 3. 각 파일을 순차적으로 처리
    success_count = 0
    failed_files = []
    
    for i, filename in enumerate(docx_files, 1):
        print(f"\n📄 [{i}/{len(docx_files)}] 처리 중: {filename}")
        print("-" * 60)
        
        try:
            # DOCX 파일 변환
            doc_info = temp_universal.get_docx_content_by_filename_universal(filename)
            
            if not doc_info:
                print(f"❌ {filename} 변환 실패")
                failed_files.append(filename)
                continue
            
            # 날짜 기반 페이지 제목 생성
            extracted_date = doc_info['extracted_date']
            if extracted_date and extracted_date != "Unknown Date":
                page_title = f"{extracted_date} Weekly"
            else:
                # 날짜 추출 실패 시 파일명에서 추출
                page_title = filename.replace("MAP팀 Weekly_", "").replace(".docx", "") + " Weekly"
            
            print(f"📝 페이지 제목: {page_title}")
            
            # Confluence 페이지 생성
            result = weekly.create_confluence_page(
                config['parent_page_id'], 
                page_title, 
                doc_info['confluence_html'], 
                config['api_token'], 
                config['base_url']
            )
            
            if result:
                print(f"✅ {filename} 처리 성공!")
                print(f"   📄 페이지 ID: {result.get('id')}")
                print(f"   📝 페이지 제목: {result.get('title')}")
                success_count += 1
            else:
                print(f"❌ {filename} Confluence 페이지 생성 실패")
                failed_files.append(filename)
                
        except Exception as e:
            print(f"❌ {filename} 처리 중 오류 발생: {str(e)}")
            failed_files.append(filename)
    
    # 4. 최종 결과 출력
    print("\n" + "=" * 80)
    print("🎉 배치 처리 완료!")
    print(f"📊 처리 결과:")
    print(f"   ✅ 성공: {success_count}개")
    print(f"   ❌ 실패: {len(failed_files)}개")
    
    if failed_files:
        print(f"\n❌ 실패한 파일들:")
        for filename in failed_files:
            print(f"   - {filename}")
    
    print(f"\n⏰ 완료 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

def main():
    """
    메인 실행 함수
    """
    print("🚀 MAP팀 Weekly 문서 전체 배치 처리 시스템")
    print("=" * 80)
    
    # 사용자 확인
    print("⚠️  주의사항:")
    print("   - weekly_file 폴더의 모든 DOCX 파일을 처리합니다")
    print("   - 각 파일마다 새로운 Confluence 페이지가 생성됩니다")
    print("   - 날짜 순서대로 순차적으로 처리됩니다")
    print("   - 이미 존재하는 페이지는 덮어쓰지 않습니다")
    print("")
    
    confirm = input("계속하시겠습니까? (y/N): ").strip().lower()
    
    if confirm in ['y', 'yes']:
        process_all_documents()
    else:
        print("❌ 배치 처리가 취소되었습니다.")

if __name__ == "__main__":
    main()

