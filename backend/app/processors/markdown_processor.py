import os
import markdown2
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from app.core.convert_engine import BaseProcessor


class MarkdownToWordProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.md')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                md_content = f.read()

            html = markdown2.markdown(md_content, extras=['tables', 'fenced-code-blocks'])
            
            doc = Document()
            
            lines = md_content.split('\n')
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                if line.startswith('# '):
                    p = doc.add_heading(line[2:], level=1)
                elif line.startswith('## '):
                    p = doc.add_heading(line[3:], level=2)
                elif line.startswith('### '):
                    p = doc.add_heading(line[4:], level=3)
                elif line.startswith('- ') or line.startswith('* '):
                    doc.add_paragraph(line[2:], style='List Bullet')
                else:
                    doc.add_paragraph(line)
            
            doc.save(output_path)
            return True
        except Exception as e:
            print(f"Markdown to Word conversion error: {e}")
            return False


class MarkdownToTxtProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.md')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            content = content.replace('**', '').replace('*', '')
            content = content.replace('`', '')
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return True
        except Exception as e:
            print(f"Markdown to TXT conversion error: {e}")
            return False


class MarkdownToHtmlProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.md')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                md_content = f.read()

            html = markdown2.markdown(
                md_content,
                extras=['tables', 'fenced-code-blocks', 'code-friendly']
            )
            
            full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Converted from Markdown</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
        code {{ background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px; }}
        pre {{ background-color: #f4f4f4; padding: 10px; border-radius: 5px; overflow-x: auto; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
{html}
</body>
</html>"""
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(full_html)
            
            return True
        except Exception as e:
            print(f"Markdown to HTML conversion error: {e}")
            return False
