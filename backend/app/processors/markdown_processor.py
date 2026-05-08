import os
import re
import markdown2
from docx import Document
from app.core.convert_engine import BaseProcessor


class MarkdownToWordProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.md')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                md_content = f.read()

            doc = Document()

            lines = md_content.split('\n')
            for line in lines:
                line = line.rstrip()
                if not line:
                    continue

                if line.startswith('### '):
                    doc.add_heading(line[4:], level=3)
                elif line.startswith('## '):
                    doc.add_heading(line[3:], level=2)
                elif line.startswith('# '):
                    doc.add_heading(line[2:], level=1)
                elif line.startswith('- ') or line.startswith('* '):
                    doc.add_paragraph(line[2:], style='List Bullet')
                elif re.match(r'^\d+\. ', line):
                    doc.add_paragraph(re.sub(r'^\d+\. ', '', line), style='List Number')
                else:
                    # 去掉行内 markdown 标记后写入
                    text = re.sub(r'\*\*(.+?)\*\*', r'\1', line)
                    text = re.sub(r'\*(.+?)\*', r'\1', text)
                    text = re.sub(r'`(.+?)`', r'\1', text)
                    doc.add_paragraph(text)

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

            # 去掉常见 markdown 标记
            content = re.sub(r'^#{1,6}\s+', '', content, flags=re.MULTILINE)
            content = re.sub(r'\*\*(.+?)\*\*', r'\1', content)
            content = re.sub(r'\*(.+?)\*', r'\1', content)
            content = re.sub(r'`(.+?)`', r'\1', content)
            content = re.sub(r'```[\s\S]*?```', lambda m: m.group(0).strip('`').strip(), content)
            content = re.sub(r'^\s*[-*]\s+', '• ', content, flags=re.MULTILINE)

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
                extras=['tables', 'fenced-code-blocks', 'code-friendly', 'strike']
            )

            full_html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Converted from Markdown</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; line-height: 1.6; }}
        h1, h2, h3 {{ border-bottom: 1px solid #eee; padding-bottom: 8px; }}
        code {{ background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px; font-size: 0.9em; }}
        pre {{ background-color: #f4f4f4; padding: 12px; border-radius: 5px; overflow-x: auto; }}
        pre code {{ background: none; padding: 0; }}
        table {{ border-collapse: collapse; width: 100%; margin: 16px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
        th {{ background-color: #f2f2f2; font-weight: 600; }}
        blockquote {{ border-left: 4px solid #ddd; margin: 0; padding-left: 16px; color: #666; }}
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


class MarkdownToPdfProcessor(BaseProcessor):
    """MD → PDF：先转 HTML，再用 weasyprint 渲染为 PDF。
    若 weasyprint 未安装则回退到 Word→PDF 路径（仅 Windows）。"""

    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.md')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            import tempfile
            html_processor = MarkdownToHtmlProcessor()
            with tempfile.NamedTemporaryFile(suffix='.html', delete=False) as tmp:
                tmp_html = tmp.name

            try:
                if not html_processor.convert(input_path, tmp_html):
                    return False

                try:
                    from weasyprint import HTML
                    HTML(filename=tmp_html).write_pdf(output_path)
                    return True
                except ImportError:
                    # weasyprint 未安装，回退：先转 docx 再转 pdf
                    import tempfile as tf
                    with tf.NamedTemporaryFile(suffix='.docx', delete=False) as tmp2:
                        tmp_docx = tmp2.name
                    word_processor = MarkdownToWordProcessor()
                    if not word_processor.convert(input_path, tmp_docx):
                        return False
                    try:
                        from docx2pdf import convert
                        convert(tmp_docx, output_path)
                        return True
                    except Exception:
                        return False
                    finally:
                        if os.path.exists(tmp_docx):
                            os.remove(tmp_docx)
            finally:
                if os.path.exists(tmp_html):
                    os.remove(tmp_html)

        except Exception as e:
            print(f"Markdown to PDF conversion error: {e}")
            return False
