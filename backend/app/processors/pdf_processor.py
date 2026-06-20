import os
from pdf2docx import Converter
import fitz
from PIL import Image
from app.core.convert_engine import BaseProcessor


class PdfToWordProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.pdf')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            cv = Converter(input_path)
            cv.convert(output_path, **{
                'new_paragraph_free_space_ratio': 0.5,
                'min_section_height': 10.0,
                'float_image_ignorable_gap': 3.0,
            })
            cv.close()
            return True
        except Exception as e:
            print(f"PDF to Word conversion error: {e}")
            return False


class PdfToImageProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.endswith('.pdf')

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            pdf_document = fitz.open(input_path)

            base_name = os.path.splitext(output_path)[0]

            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))

                if len(pdf_document) == 1:
                    img_path = output_path
                else:
                    img_path = f"{base_name}_page_{page_num + 1}.jpg"

                pix.save(img_path)

            pdf_document.close()
            return True
        except Exception as e:
            print(f"PDF to Image conversion error: {e}")
            return False