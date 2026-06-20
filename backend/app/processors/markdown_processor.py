import os
import re
import markdown2
from docx import Document
from docx.shared import Pt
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
            i = 0
            while i < len(lines):
                line = lines[i]
                line = line.rstrip()
                if not line:
                    i += 1
                    continue

                if self._is_table_header(lines, i):
                    table_lines = [lines[i].rstrip()]
                    i += 2
                    while i < len(lines) and self._is_table_row(lines[i]):
                        table_lines.append(lines[i].rstrip())
                        i += 1
                    self._add_table(doc, table_lines)
                    continue

                if line.startswith('### '):
                    self._add_inline_runs(doc.add_heading(level=3), line[4:])
                elif line.startswith('## '):
                    self._add_inline_runs(doc.add_heading(level=2), line[3:])
                elif line.startswith('# '):
                    self._add_inline_runs(doc.add_heading(level=1), line[2:])
                elif line.startswith('- ') or line.startswith('* '):
                    self._add_inline_runs(doc.add_paragraph(style='List Bullet'), line[2:])
                elif re.match(r'^\d+\. ', line):
                    self._add_inline_runs(
                        doc.add_paragraph(style='List Number'),
                        re.sub(r'^\d+\. ', '', line)
                    )
                elif line.startswith('> '):
                    paragraph = doc.add_paragraph()
                    paragraph.paragraph_format.left_indent = Pt(18)
                    self._add_inline_runs(paragraph, line[2:])
                else:
                    self._add_inline_runs(doc.add_paragraph(), line)
                i += 1

            doc.save(output_path)
            return True
        except Exception as e:
            print(f"Markdown to Word conversion error: {e}")
            return False

    def _add_inline_runs(self, paragraph, text: str):
        pattern = re.compile(r'(\*\*.+?\*\*|`.+?`|\*[^*]+?\*)')
        pos = 0
        for match in pattern.finditer(text):
            if match.start() > pos:
                paragraph.add_run(text[pos:match.start()])

            token = match.group(0)
            if token.startswith('**') and token.endswith('**'):
                run = paragraph.add_run(token[2:-2])
                run.bold = True
            elif token.startswith('*') and token.endswith('*'):
                run = paragraph.add_run(token[1:-1])
                run.italic = True
            elif token.startswith('`') and token.endswith('`'):
                run = paragraph.add_run(token[1:-1])
                run.font.name = 'Consolas'
            pos = match.end()

        if pos < len(text):
            paragraph.add_run(text[pos:])

    def _is_table_row(self, line: str) -> bool:
        stripped = line.strip()
        return stripped.startswith('|') and stripped.endswith('|') and stripped.count('|') >= 2

    def _is_table_separator(self, line: str) -> bool:
        if not self._is_table_row(line):
            return False
        cells = self._split_table_row(line)
        return bool(cells) and all(re.match(r'^:?-{3,}:?$', cell.strip()) for cell in cells)

    def _is_table_header(self, lines: list[str], index: int) -> bool:
        return (
            index + 1 < len(lines)
            and self._is_table_row(lines[index])
            and self._is_table_separator(lines[index + 1])
        )

    def _split_table_row(self, line: str) -> list[str]:
        return [cell.strip() for cell in line.strip().strip('|').split('|')]

    def _add_table(self, doc: Document, rows: list[str]):
        parsed_rows = [self._split_table_row(row) for row in rows]
        if not parsed_rows:
            return

        col_count = max(len(row) for row in parsed_rows)
        table = doc.add_table(rows=len(parsed_rows), cols=col_count)
        table.style = 'Table Grid'

        for row_index, row in enumerate(parsed_rows):
            for col_index in range(col_count):
                cell = table.cell(row_index, col_index)
                text = row[col_index] if col_index < len(row) else ''
                paragraph = cell.paragraphs[0]
                self._add_inline_runs(paragraph, text)
                if row_index == 0:
                    for run in paragraph.runs:
                        run.bold = True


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
    """MD → PDF：用 PyMuPDF 的 HTML Story 引擎分页渲染，避免依赖 Word 自动化。"""

    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.md')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            import fitz

            with open(input_path, 'r', encoding='utf-8') as f:
                md_content = f.read()

            html = markdown2.markdown(
                md_content,
                extras=['tables', 'fenced-code-blocks', 'code-friendly', 'strike']
            )
            css = """
body {
  font-family: sans-serif;
  font-size: 10.5pt;
  line-height: 1.6;
  color: #222;
}
h1 { font-size: 22pt; margin: 0 0 14pt; }
h2 { font-size: 17pt; margin: 18pt 0 10pt; }
h3 { font-size: 14pt; margin: 14pt 0 8pt; }
p { margin: 0 0 8pt; }
ul, ol { margin: 0 0 10pt 18pt; }
li { margin: 0 0 4pt; }
blockquote {
  border-left: 3px solid #ccc;
  color: #666;
  margin: 8pt 0;
  padding-left: 10pt;
}
table {
  border-collapse: collapse;
  width: 100%;
  margin: 10pt 0;
}
th, td {
  border: 1px solid #999;
  padding: 4pt 6pt;
  vertical-align: top;
}
th {
  background: #f2f2f2;
  font-weight: bold;
}
code {
  background: #f4f4f4;
  padding: 1pt 3pt;
  font-family: monospace;
}
pre {
  background: #f4f4f4;
  padding: 8pt;
  white-space: pre-wrap;
}
"""
            story = fitz.Story(html, user_css=css)
            writer = fitz.DocumentWriter(output_path)
            page_rect = fitz.Rect(0, 0, 595, 842)
            content_rect = fitz.Rect(48, 48, 547, 794)

            def rectfn(rect_num, filled):
                return page_rect, content_rect, fitz.Identity

            story.write(writer, rectfn)
            writer.close()
            return os.path.exists(output_path) and os.path.getsize(output_path) > 0
        except Exception as e:
            print(f"Markdown to PDF conversion error: {e}")
            return False
