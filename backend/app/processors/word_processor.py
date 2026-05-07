import os
from docx import Document
from app.core.convert_engine import BaseProcessor


class WordToTxtProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.docx')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            doc = Document(input_path)
            
            text_content = []
            for paragraph in doc.paragraphs:
                text_content.append(paragraph.text)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(text_content))
            
            return True
        except Exception as e:
            print(f"Word to TXT conversion error: {e}")
            return False


class WordToPdfProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.docx')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            import sys
            if sys.platform == 'win32':
                from docx2pdf import convert
                convert(input_path, output_path)
                return True
            else:
                return False
        except Exception as e:
            print(f"Word to PDF conversion error: {e}")
            return False
