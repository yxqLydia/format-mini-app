import os
from PIL import Image
import img2pdf
from app.core.convert_engine import BaseProcessor


class ImageToPdfProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        valid_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif']
        return any(input_path.lower().endswith(ext) for ext in valid_extensions)

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(input_path))
            return True
        except Exception as e:
            print(f"Image to PDF conversion error: {e}")
            return False


class ImageCompressProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        valid_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
        return any(input_path.lower().endswith(ext) for ext in valid_extensions)

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            img = Image.open(input_path)
            
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            
            img.save(output_path, 'JPEG', quality=85, optimize=True)
            return True
        except Exception as e:
            print(f"Image compression error: {e}")
            return False
