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
        import sys
        if sys.platform != 'win32':
            raise RuntimeError("Word 转 PDF 仅支持 Windows 服务器（依赖本机 Microsoft Word）")

        # docx2pdf 通过 COM 调用 Word。后台任务跑在非主线程，
        # 必须先 CoInitialize，否则会抛 "CoInitialize has not been called"。
        import pythoncom
        pythoncom.CoInitialize()
        try:
            from docx2pdf import convert
            convert(input_path, output_path)
        finally:
            pythoncom.CoUninitialize()

        if not os.path.exists(output_path):
            raise RuntimeError("Word 转 PDF 未生成输出文件，请确认服务器已安装 Microsoft Word（不支持 WPS）")
        return True


class DocToDocxProcessor(BaseProcessor):
    """DOC → DOCX：老版 Word 97-2003 二进制格式升级为 OpenXML。
    python-docx 无法读 .doc，只能借助本机 Word 通过 COM 另存为 docx。"""

    def validate_input(self, input_path: str) -> bool:
        return input_path.lower().endswith('.doc')

    def convert(self, input_path: str, output_path: str) -> bool:
        import sys
        if sys.platform != 'win32':
            raise RuntimeError("DOC 转 DOCX 仅支持 Windows 服务器（依赖本机 Microsoft Word）")

        # 与 WordToPdfProcessor 一致：后台任务跑在非主线程，必须先 CoInitialize
        import pythoncom
        pythoncom.CoInitialize()
        word = None
        doc = None
        try:
            import win32com.client
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            word.DisplayAlerts = 0  # 抑制弹窗，避免老 .doc 触发“格式转换”对话框卡住

            # Word COM 对路径要求绝对路径
            doc = word.Documents.Open(
                os.path.abspath(input_path),
                ReadOnly=True,
                AddToRecentFiles=False,
            )
            # FileFormat=16 即 wdFormatXMLDocument（.docx）
            doc.SaveAs2(os.path.abspath(output_path), FileFormat=16)
        finally:
            try:
                if doc is not None:
                    doc.Close(SaveChanges=0)
            except Exception:
                pass
            try:
                if word is not None:
                    word.Quit()
            except Exception:
                pass
            pythoncom.CoUninitialize()

        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
            raise RuntimeError("DOC 转 DOCX 未生成输出文件，请确认服务器已安装 Microsoft Word（不支持 WPS）")
        return True
