import requests
import json
from datetime import datetime
import temp_universal  # 범용 시스템 import
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

def get_confluence_config():
    """
    .env 파일에서 Confluence 설정을 가져오는 함수
    
    Returns:
        dict: Confluence 설정 정보
    """
    
    return {
        'base_url': os.getenv('CONFLUENCE_BASE_URL'),
        'api_token': os.getenv('CONFLUENCE_API_TOKEN'),
        'space_key': os.getenv('CONFLUENCE_SPACE_KEY'),
        'parent_page_id': os.getenv('CONFLUENCE_PARENT_PAGE_ID'),
        'weekly_files_path': os.getenv('WEEKLY_FILES_PATH')
    }

def create_confluence_page(parent_id, title, content, token, base_url):
    """
    Confluence REST API를 통해 새로운 페이지를 생성하는 함수
    
    Args:
        parent_id (str): 부모 페이지 ID
        title (str): 페이지 제목
        content (str): 페이지 내용
        token (str): Bearer 토큰
        base_url (str): Confluence 기본 URL
    
    Returns:
        dict: 생성된 페이지 정보
    """
    
    # API 엔드포인트
    url = f"{base_url}/rest/api/content"
    
    # 헤더 설정
    headers = {
        'Authorization': f'Bearer {token}',
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    }
    
    # 요청 본문 구성 (Confluence REST API 형식에 맞춤)
    payload = {
        "type": "page",
        "title": title,
        "space": {"key": os.getenv('CONFLUENCE_SPACE_KEY')},
        "ancestors": [{"id": parent_id}],
        "body": {
            "storage": {
                "value": content,
                "representation": "storage"
            }
        }
    }
    
    try:
        print(f"🚀 Confluence 페이지 생성 중...")
        print(f"📡 URL: {url}")
        print(f"📝 제목: {title}")
        print(f"👨‍💻 부모 페이지 ID: {parent_id}")
        print("-" * 60)
        
        # API 요청
        response = requests.post(url, headers=headers, json=payload)
        
        # 응답 상태 확인
        print(f"📊 HTTP 상태 코드: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 페이지 생성 성공!")
            return data
        else:
            print(f"❌ 페이지 생성 실패!")
            print(f"오류 메시지: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 네트워크 오류 발생: {str(e)}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ JSON 파싱 오류: {str(e)}")
        return None

def update_confluence_page(page_id, title, content, token, base_url):
    """
    Confluence REST API를 통해 기존 페이지를 수정하는 함수
    
    Args:
        page_id (str): 페이지 ID
        title (str): 페이지 제목
        content (str): 페이지 내용
        token (str): Bearer 토큰
        base_url (str): Confluence 기본 URL
    
    Returns:
        dict: 수정된 페이지 정보
    """
    
    # 먼저 현재 페이지 정보를 가져와서 버전 정보 획득
    get_url = f"{base_url}/rest/api/content/{page_id}"
    headers = {
        'Authorization': f'Bearer {token}',
        'Accept': 'application/json'
    }
    
    try:
        print(f"📄 기존 페이지 정보 조회 중...")
        get_response = requests.get(get_url, headers=headers)
        
        if get_response.status_code != 200:
            print(f"❌ 페이지 조회 실패: {get_response.status_code}")
            print(f"오류 메시지: {get_response.text}")
            return None
        
        current_page = get_response.json()
        current_version = current_page['version']['number']
        
        # 페이지 업데이트 API 엔드포인트
        update_url = f"{base_url}/rest/api/content/{page_id}"
        
        # 요청 본문 구성
        payload = {
            "id": page_id,
            "type": "page",
            "title": title,
            "version": {
                "number": current_version + 1
            },
            "body": {
                "storage": {
                    "value": content,
                    "representation": "storage"
                }
            }
        }
        
        print(f"🔄 Confluence 페이지 수정 중...")
        print(f"📡 URL: {update_url}")
        print(f"📝 제목: {title}")
        print(f"🆔 페이지 ID: {page_id}")
        print(f"🔢 버전: {current_version} -> {current_version + 1}")
        print("-" * 60)
        
        # API 요청
        response = requests.put(update_url, headers=headers, json=payload)
        
        # 응답 상태 확인
        print(f"📊 HTTP 상태 코드: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ 페이지 수정 성공!")
            return data
        else:
            print(f"❌ 페이지 수정 실패!")
            print(f"오류 메시지: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 네트워크 오류 발생: {str(e)}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ JSON 파싱 오류: {str(e)}")
        return None

def create_weekly_report_page(filename, parent_id, token, base_url):
    """
    주간 보고서 페이지를 생성하는 메인 함수
    
    Args:
        filename (str): DOCX 파일명
        parent_id (str): 부모 페이지 ID
        token (str): Bearer 토큰
        base_url (str): Confluence 기본 URL
    
    Returns:
        dict: 생성된 페이지 정보
    """
    
    print("🚀 주간 보고서 페이지 생성 시작")
    print(f"⏰ 실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # 1. DOCX 파일에서 내용 추출 (범용 시스템 사용)
    print("📄 DOCX 파일 내용 추출 중...")
    doc_info = temp_universal.get_docx_content_by_filename_universal(filename)
    
    if not doc_info:
        print("❌ DOCX 파일 읽기 실패!")
        return None
    
    # 2. 날짜 기반 페이지 제목 생성
    extracted_date = doc_info['extracted_date']
    if extracted_date:
        page_title = f"{extracted_date} Weekly"
    else:
        # 날짜 추출 실패 시 파일명에서 추출
        page_title = filename.replace("MAP팀 Weekly_", "").replace(".docx", "") + " Weekly"
    
    print(f"📝 생성될 페이지 제목: {page_title}")
    
    # 3. Confluence HTML 내용 사용
    print("🔄 범용 시스템으로 변환된 Confluence 형식 내용 사용 중...")
    confluence_content = doc_info['confluence_html']
    
    # 4. Confluence 페이지 생성
    print("📝 Confluence 페이지 생성 중...")
    page_result = create_confluence_page(parent_id, page_title, confluence_content, token, base_url)
    
    if page_result:
        print(f"\n🎉 페이지 생성 완료!")
        print(f"📄 페이지 ID: {page_result.get('id')}")
        print(f"📝 페이지 제목: {page_result.get('title')}")
        print(f"🔗 페이지 URL: {page_result.get('_links', {}).get('webui', 'N/A')}")
        
        return page_result
    else:
        print(f"\n❌ 페이지 생성 실패!")
        return None

def update_weekly_report_page(page_id, filename, token, base_url):
    """
    기존 주간 보고서 페이지를 수정하는 메인 함수
    
    Args:
        page_id (str): 페이지 ID
        filename (str): DOCX 파일명
        token (str): Bearer 토큰
        base_url (str): Confluence 기본 URL
    
    Returns:
        dict: 수정된 페이지 정보
    """
    
    print("🔄 주간 보고서 페이지 수정 시작")
    print(f"⏰ 실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # 1. DOCX 파일에서 내용 추출 (범용 시스템 사용)
    print("📄 DOCX 파일 내용 추출 중...")
    doc_info = temp_universal.get_docx_content_by_filename_universal(filename)
    
    if not doc_info:
        print("❌ DOCX 파일 읽기 실패!")
        return None
    
    # 2. 날짜 기반 페이지 제목 생성
    extracted_date = doc_info['extracted_date']
    if extracted_date:
        page_title = f"{extracted_date} Weekly"
    else:
        # 날짜 추출 실패 시 파일명에서 추출
        page_title = filename.replace("MAP팀 Weekly_", "").replace(".docx", "") + " Weekly"
    
    print(f"📝 수정될 페이지 제목: {page_title}")
    
    # 3. Confluence HTML 내용 사용
    print("🔄 범용 시스템으로 변환된 Confluence 형식 내용 사용 중...")
    confluence_content = doc_info['confluence_html']
    
    # 4. Confluence 페이지 수정
    print("🔄 Confluence 페이지 수정 중...")
    page_result = update_confluence_page(page_id, page_title, confluence_content, token, base_url)
    
    if page_result:
        print(f"\n🎉 페이지 수정 완료!")
        print(f"📄 페이지 ID: {page_result.get('id')}")
        print(f"📝 페이지 제목: {page_result.get('title')}")
        print(f"🔗 페이지 URL: {page_result.get('_links', {}).get('webui', 'N/A')}")
        
        return page_result
    else:
        print(f"\n❌ 페이지 수정 실패!")
        return None

def main():
    """
    메인 실행 함수
    """
    
    print("🚀 주간 보고서 Confluence 페이지 관리 시스템")
    print(f"⏰ 실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # 환경 설정 로드
    config = get_confluence_config()
    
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
    
    # 처리할 파일명
    filename = "MAP팀 Weekly_250214.docx"
    
    # 사용자 선택
    print(f"\n📋 처리할 파일: {filename}")
    print("선택하세요:")
    print("1. 새 페이지 생성")
    print("2. 기존 페이지 수정")
    
    choice = input("선택 (1 또는 2): ").strip()
    
    if choice == "1":
        # 새 페이지 생성
        result = create_weekly_report_page(
            filename, 
            config['parent_page_id'], 
            config['api_token'], 
            config['base_url']
        )
    elif choice == "2":
        # 기존 페이지 수정
        page_id = "835279432"  # 250214 파일 업데이트용 페이지 ID
        result = update_weekly_report_page(
            page_id, 
            filename, 
            config['api_token'], 
            config['base_url']
        )
    else:
        print("❌ 잘못된 선택입니다.")
        return
    
    if result:
        print(f"\n✅ 작업 완료!")
        print(f"📊 처리된 페이지 정보:")
        print(f"   - ID: {result.get('id')}")
        print(f"   - 제목: {result.get('title')}")
        print(f"   - 상태: {result.get('status')}")
        print(f"   - 버전: {result.get('version', {}).get('number', 'N/A')}")
    else:
        print(f"\n❌ 작업 실패!")

if __name__ == "__main__":
    main()