import os
from PIL import Image, ImageOps
import img2pdf
from app.core.convert_engine import BaseProcessor

try:
    import cairosvg
    _cairosvg_available = True
except OSError:
    _cairosvg_available = False


class SvgToPngProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.lower().endswith('.svg')

    def convert(self, input_path: str, output_path: str) -> bool:
        if not _cairosvg_available:
            print("SVG conversion unavailable: Cairo library not installed")
            return False
        try:
            cairosvg.svg2png(url=input_path, write_to=output_path, scale=2.0)
            return True
        except Exception as e:
            print(f"SVG to PNG conversion error: {e}")
            return False



class ImageToPdfProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        valid_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif']
        return any(input_path.lower().endswith(ext) for ext in valid_extensions)

    def convert(self, input_path: str, output_path: str) -> bool:
        try:
            img = Image.open(input_path)
            img = ImageOps.exif_transpose(img)
            if img.mode in ('RGBA', 'LA', 'P'):
                img = img.convert('RGB')
            img.save(output_path, 'PDF', quality=95)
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
