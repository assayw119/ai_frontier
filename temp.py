import os
from docx import Document
from datetime import datetime
import re
import html

def read_docx_full_content(file_path):
    """
    DOCX 파일의 전체 내용을 읽어서 Confluence 형식으로 변환하는 함수
    
    Args:
        file_path (str): DOCX 파일 경로
    
    Returns:
        dict: 문서 정보 (title, content, metadata)
    """
    
    try:
        print(f"📄 파일 읽기 시작: {os.path.basename(file_path)}")
        
        # DOCX 파일 열기
        doc = Document(file_path)
        
        # 문서 정보 수집
        doc_info = {
            'filename': os.path.basename(file_path),
            'title': '',
            'content': '',
            'confluence_content': '',
            'paragraphs': [],
            'tables': [],
            'metadata': {
                'paragraph_count': 0,
                'table_count': 0,
                'word_count': 0,
                'file_size': os.path.getsize(file_path) if os.path.exists(file_path) else 0
            }
        }
        
        # Confluence 형식으로 변환된 내용
        confluence_html = ""
        
        # 단락(Paragraph) 처리
        print("📝 단락 정보 추출 중...")
        for i, paragraph in enumerate(doc.paragraphs):
            paragraph_text = paragraph.text.strip()
            if paragraph_text:  # 빈 단락 제외
                paragraph_info = {
                    'index': i,
                    'text': paragraph_text,
                    'style': paragraph.style.name if paragraph.style else 'Normal',
                    'runs': []
                }
                
                # 런(Run) 정보 수집 (서식 정보)
                for run in paragraph.runs:
                    if run.text.strip():
                        run_info = {
                            'text': run.text.strip(),
                            'bold': run.bold,
                            'italic': run.italic,
                            'underline': run.underline
                        }
                        paragraph_info['runs'].append(run_info)
                
                doc_info['paragraphs'].append(paragraph_info)
                
                # Confluence HTML 변환
                confluence_html += convert_paragraph_to_confluence_html(paragraph, paragraph_text)
        
        # 테이블(Table) 처리 - 테이블 없이 내용만 추출
        print("📊 테이블 내용 추출 중...")
        for i, table in enumerate(doc.tables):
            table_data = []
            
            for row in table.rows:
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    if cell_text:
                        table_data.append(cell_text)
                        
                        # 셀 내용을 구조화된 HTML로 변환 (테이블 없이)
                        formatted_content = format_content_with_hierarchy(cell_text)
                        confluence_html += formatted_content
            
            if table_data:
                doc_info['tables'].append({
                    'index': i,
                    'data': table_data
                })
        
        # 제목 추출 (첫 번째 단락 또는 특정 패턴)
        if doc_info['paragraphs']:
            first_para = doc_info['paragraphs'][0]['text']
            # 날짜 패턴이 포함된 제목 추출
            date_pattern = r'(\d{6}|\d{2}/\d{2}|\d{4}-\d{2}-\d{2})'
            if re.search(date_pattern, first_para):
                doc_info['title'] = first_para
            else:
                doc_info['title'] = first_para[:50] + "..." if len(first_para) > 50 else first_para
        
        # 원본 텍스트 내용 구성
        doc_info['content'] = '\n\n'.join([p['text'] for p in doc_info['paragraphs']])
        
        # Confluence HTML 내용 설정
        doc_info['confluence_content'] = confluence_html
        
        # 통계 정보 계산
        doc_info['metadata']['paragraph_count'] = len(doc_info['paragraphs'])
        doc_info['metadata']['table_count'] = len(doc_info['tables'])
        doc_info['metadata']['word_count'] = len(doc_info['content'].split())
        
        print(f"✅ 파일 읽기 완료!")
        print(f"📊 통계: {doc_info['metadata']['paragraph_count']}개 단락, {doc_info['metadata']['table_count']}개 테이블, {doc_info['metadata']['word_count']}개 단어")
        
        return doc_info
        
    except Exception as e:
        print(f"❌ 파일 읽기 오류: {str(e)}")
        return None

def format_content_with_hierarchy(content_text):
    """
    내용을 정확한 계층 구조가 있는 Confluence HTML 형식으로 변환하는 함수
    
    Args:
        content_text (str): 내용 텍스트
    
    Returns:
        str: Confluence HTML 형식
    """
    
    if not content_text:
        return ""
    
    # 줄바꿈으로 분리하여 각 줄을 처리
    lines = content_text.split('\n')
    formatted_lines = []
    current_list_items = []
    
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
            
        # HTML 이스케이프 처리
        escaped_line = html.escape(line)
        
        # 계층 구조 판단
        if i == 0:
            # 첫 번째 줄: 최상위 제목 (H2)
            formatted_lines.append(f"<h2>{escaped_line}</h2>")
            
        elif 'MAP 1.5고도화' in line or 'MAP 2.0 Readiness 확보' in line or 'MWC 2025 준비' in line:
            # 주요 섹션 제목 (H2)
            # 이전 리스트가 있다면 마무리
            if current_list_items:
                formatted_lines.append('<ul>')
                for item in current_list_items:
                    formatted_lines.append(f'<li>{item}</li>')
                formatted_lines.append('</ul>')
                current_list_items = []
            
            formatted_lines.append(f"<h2>{escaped_line}</h2>")
            
        elif 'Deep Dive 준비' in line or '논의' in line or 'MongoDB PoC 검토' in line or 'Compax Workshop' in line or 'MAP 2.0 사업 범위' in line:
            # 하위 섹션 제목 (H3)
            # 이전 리스트가 있다면 마무리
            if current_list_items:
                formatted_lines.append('<ul>')
                for item in current_list_items:
                    formatted_lines.append(f'<li>{item}</li>')
                formatted_lines.append('</ul>')
                current_list_items = []
                
            formatted_lines.append(f"<h3>{escaped_line}</h3>")
            
        elif '단기)' in line or '중기)' in line or '장기)' in line:
            # MongoDB PoC의 하위 섹션 (H4)
            # 이전 리스트가 있다면 마무리
            if current_list_items:
                formatted_lines.append('<ul>')
                for item in current_list_items:
                    formatted_lines.append(f'<li>{item}</li>')
                formatted_lines.append('</ul>')
                current_list_items = []
                
            formatted_lines.append(f"<h4>{escaped_line}</h4>")
            
        elif 'w/' in line and ('Agent팀' in line or 'SKCC' in line or 'NOVA' in line):
            # 하위 항목들 (글머리 기호)
            current_list_items.append(escaped_line)
            
        elif line.startswith('출장') or line.startswith('Business') or line.startswith('전시'):
            # MWC 관련 하위 항목들
            current_list_items.append(escaped_line)
            
        else:
            # 이전 리스트가 있다면 마무리
            if current_list_items:
                formatted_lines.append('<ul>')
                for item in current_list_items:
                    formatted_lines.append(f'<li>{item}</li>')
                formatted_lines.append('</ul>')
                current_list_items = []
                
            # 일반 문단 (P)
            formatted_lines.append(f"<p>{escaped_line}</p>")
    
    # 마지막 리스트가 있다면 마무리
    if current_list_items:
        formatted_lines.append('<ul>')
        for item in current_list_items:
            formatted_lines.append(f'<li>{item}</li>')
        formatted_lines.append('</ul>')
    
    return ''.join(formatted_lines)

def get_indent_level(line):
    """
    줄의 들여쓰기 레벨을 계산하는 함수
    
    Args:
        line (str): 줄 텍스트
    
    Returns:
        int: 들여쓰기 레벨
    """
    
    if not line:
        return 0
    
    # 탭이나 공백으로 시작하는 경우
    if line.startswith('\t'):
        return 1
    elif line.startswith('  '):
        return 1
    elif line.startswith('    '):
        return 2
    else:
        return 0

def convert_paragraph_to_confluence_html(paragraph, text):
    """
    DOCX 단락을 Confluence HTML 형식으로 변환하는 함수
    
    Args:
        paragraph: DOCX 단락 객체
        text (str): 단락 텍스트
    
    Returns:
        str: Confluence HTML 형식
    """
    
    if not text:
        return ""
    
    # HTML 이스케이프 처리
    escaped_text = html.escape(text)
    
    # 스타일 기반 변환
    style_name = paragraph.style.name.lower() if paragraph.style else 'normal'
    
    # 제목 스타일 처리
    if 'heading 1' in style_name or 'title' in style_name:
        return f"<h1>{escaped_text}</h1>"
    elif 'heading 2' in style_name:
        return f"<h2>{escaped_text}</h2>"
    elif 'heading 3' in style_name:
        return f"<h3>{escaped_text}</h3>"
    elif 'heading 4' in style_name:
        return f"<h4>{escaped_text}</h4>"
    elif 'heading 5' in style_name:
        return f"<h5>{escaped_text}</h5>"
    elif 'heading 6' in style_name:
        return f"<h6>{escaped_text}</h6>"
    
    # 글머리 기호 및 번호 목록 처리
    if text.startswith('•') or text.startswith('-') or text.startswith('*'):
        return f"<ul><li>{escaped_text[1:].strip()}</li></ul>"
    elif re.match(r'^\d+\.', text):
        return f"<ol><li>{escaped_text[re.search(r'^\d+\.', text).end():].strip()}</li></ol>"
    
    # 들여쓰기 처리 (탭이나 공백으로 시작하는 경우)
    if text.startswith('\t') or text.startswith('    '):
        indent_level = len(text) - len(text.lstrip())
        if indent_level > 0:
            return f"<div style='margin-left: {indent_level * 20}px;'>{escaped_text}</div>"
    
    # 일반 단락
    return f"<p>{escaped_text}</p>"

def extract_date_from_filename(filename):
    """
    파일명에서 날짜를 추출하는 함수
    
    Args:
        filename (str): 파일명
    
    Returns:
        str: 추출된 날짜 (MM/DD 형식)
    """
    
    # 파일명에서 날짜 패턴 추출 (예: Weekly_250214 -> 02/14)
    date_pattern = r'(\d{6})'  # 6자리 숫자 패턴
    match = re.search(date_pattern, filename)
    
    if match:
        date_str = match.group(1)
        # YYMMDD 형식을 MM/DD 형식으로 변환
        if len(date_str) == 6:
            year = date_str[:2]
            month = date_str[2:4]
            day = date_str[4:6]
            return f"{month}/{day}"
    
    return None

def get_docx_content_by_filename(filename):
    """
    파일명으로 DOCX 파일의 내용을 가져오는 함수
    
    Args:
        filename (str): 파일명
    
    Returns:
        dict: 문서 정보
    """
    
    weekly_folder = "/Users/1113474/Documents/ai_frontier/weekly_file"
    file_path = os.path.join(weekly_folder, filename)
    
    if not os.path.exists(file_path):
        print(f"❌ 파일을 찾을 수 없습니다: {file_path}")
        return None
    
    return read_docx_full_content(file_path)

def main():
    """
    테스트용 메인 함수
    """
    
    print("🚀 DOCX 파일 전체 내용 읽기 테스트")
    print(f"⏰ 실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # 테스트 파일
    test_filename = "MAP팀 Weekly_250214.docx"
    
    # 파일 내용 읽기
    doc_info = get_docx_content_by_filename(test_filename)
    
    if doc_info:
        print(f"\n📋 문서 정보:")
        print(f"제목: {doc_info['title']}")
        print(f"파일명: {doc_info['filename']}")
        print(f"단락 수: {doc_info['metadata']['paragraph_count']}")
        print(f"테이블 수: {doc_info['metadata']['table_count']}")
        print(f"단어 수: {doc_info['metadata']['word_count']}")
        
        # 날짜 추출 테스트
        extracted_date = extract_date_from_filename(test_filename)
        print(f"추출된 날짜: {extracted_date}")
        
        # Confluence HTML 내용 미리보기
        print(f"\n📄 Confluence HTML 미리보기 (처음 500자):")
        print("-" * 40)
        preview = doc_info['confluence_content'][:500]
        print(preview)
        if len(doc_info['confluence_content']) > 500:
            print("... (더 많은 내용이 있습니다)")
        print("-" * 40)
        
        print(f"\n🎉 테스트 완료!")
        return doc_info
    else:
        print(f"\n❌ 테스트 실패!")
        return None

if __name__ == "__main__":
    main()