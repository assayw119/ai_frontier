import os
from docx import Document
from datetime import datetime
import re
import html

class UniversalDocxConverter:
    """
    완전히 범용적인 DOCX → Confluence 변환기 (모든 하드코딩 제거)
    """
    
    def __init__(self):
        pass
        
    def convert_docx_to_confluence(self, file_path):
        """
        DOCX 파일을 Confluence HTML로 변환 (서식 정보 기반)
        
        Args:
            file_path (str): DOCX 파일 경로
            
        Returns:
            dict: 변환된 문서 정보
        """
        print(f"📄 DOCX 파일 읽기: {os.path.basename(file_path)}")
        
        doc = Document(file_path)
        html_parts = []
        
        # 테이블에서 내용 추출 (서식 정보 포함)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        if para.text.strip():
                            html_parts.append(self._convert_paragraph_with_format(para))
        
        # 테이블이 없으면 일반 단락에서 추출 (서식 정보 포함)
        if not html_parts:
            for para in doc.paragraphs:
                if para.text.strip():
                    html_parts.append(self._convert_paragraph_with_format(para))
        
        confluence_html = '\n'.join(html_parts)
        
        return {
            'filename': os.path.basename(file_path),
            'confluence_html': confluence_html,
            'extracted_date': self._extract_date_from_filename(os.path.basename(file_path))
        }
    
    def _convert_paragraph_with_format(self, paragraph):
        """
        단락을 서식 정보와 함께 Confluence HTML로 변환
        
        Args:
            paragraph: DOCX 단락 객체
            
        Returns:
            str: HTML 변환된 텍스트
        """
        text = paragraph.text.strip()
        if not text:
            return ""
        
        # HTML 이스케이프
        escaped_text = html.escape(text)
        
        # 서식 정보 분석
        format_info = self._analyze_paragraph_format(paragraph)
        
        # 제목 감지 (서식 기반)
        if self._is_heading_by_format(format_info):
            return f"<h3>{escaped_text}</h3>"
        
        # 나머지는 목록 항목
        return f"<li>{escaped_text}</li>"
    
    def _analyze_paragraph_format(self, paragraph):
        """
        단락의 서식 정보를 분석
        
        Args:
            paragraph: DOCX 단락 객체
            
        Returns:
            dict: 서식 분석 정보
        """
        format_info = {
            'has_bold': False,
            'has_italic': False,
            'has_underline': False,
            'font_sizes': [],
            'style_name': paragraph.style.name if paragraph.style else 'Normal',
            'alignment': paragraph.alignment,
            'bold_ratio': 0.0,
            'total_runs': 0,
            'bold_runs': 0
        }
        
        total_chars = len(paragraph.text)
        bold_chars = 0
        
        for run in paragraph.runs:
            if run.text.strip():
                format_info['total_runs'] += 1
                
                if run.bold:
                    format_info['has_bold'] = True
                    format_info['bold_runs'] += 1
                    bold_chars += len(run.text)
                
                if run.italic:
                    format_info['has_italic'] = True
                
                if run.underline:
                    format_info['has_underline'] = True
                
                if run.font.size:
                    format_info['font_sizes'].append(run.font.size.pt)
        
        # Bold 비율 계산
        if total_chars > 0:
            format_info['bold_ratio'] = bold_chars / total_chars
        
        return format_info
    
    def _is_heading_by_format(self, format_info):
        """
        서식 정보를 기반으로 제목 여부 판단
        
        Args:
            format_info (dict): 서식 분석 정보
            
        Returns:
            bool: 제목 여부
        """
        # 1. 스타일 이름이 Heading으로 시작하는 경우
        if format_info['style_name'].lower().startswith('heading'):
            return True
        
        # 2. Bold 비율이 높은 경우 (50% 이상)
        if format_info['bold_ratio'] >= 0.5:
            return True
        
        # 3. 모든 런이 Bold인 경우
        if (format_info['has_bold'] and 
            format_info['total_runs'] > 0 and 
            format_info['bold_runs'] == format_info['total_runs']):
            return True
        
        return False
    
    def _extract_date_from_filename(self, filename):
        """
        파일명에서 날짜 추출
        
        Args:
            filename (str): 파일명
            
        Returns:
            str: 추출된 날짜
        """
        match = re.search(r'(\d{2})(\d{2})(\d{2})', filename)
        if match:
            return f"{match.group(2)}/{match.group(3)}"
        return "Unknown Date"


def get_docx_content_by_filename_universal(filename):
    """
    범용 DOCX 파일 읽기 함수
    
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
    
    converter = UniversalDocxConverter()
    return converter.convert_docx_to_confluence(file_path)


def main():
    """
    완전히 범용적인 DOCX 변환 시스템 테스트
    """
    print("🚀 완전히 범용적인 DOCX → Confluence 변환 시스템")
    print(f"⏰ 실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # 테스트 파일
    test_filename = "MAP팀 Weekly_250214.docx"
    
    # 파일 변환
    doc_info = get_docx_content_by_filename_universal(test_filename)
    
    if doc_info:
        print(f"\n📋 변환된 문서 정보:")
        print(f"파일명: {doc_info['filename']}")
        print(f"추출된 날짜: {doc_info['extracted_date']}")
        
        # HTML 미리보기
        print(f"\n📄 Confluence HTML 미리보기 (처음 500자):")
        print("-" * 40)
        preview = doc_info['confluence_html'][:500]
        print(preview)
        if len(doc_info['confluence_html']) > 500:
            print("... (더 많은 내용이 있습니다)")
        print("-" * 40)
        
        print(f"\n🎉 완전히 범용적인 변환 시스템 테스트 완료!")
        return doc_info
    else:
        print(f"\n❌ 변환 실패!")
        return None


if __name__ == "__main__":
    main()