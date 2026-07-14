import resvg_py  # Rust SVG 渲染器:原生支持渐变/滤镜/透明,系统字体回退可渲染中文
from PIL import Image, ImageOps
import img2pdf
from app.core.convert_engine import BaseProcessor


class SvgToPngProcessor(BaseProcessor):
    def validate_input(self, input_path: str) -> bool:
        return input_path.lower().endswith('.svg')

    def convert(self, input_path: str, output_path: str) -> bool:
        # 用 resvg 渲染 SVG:它原生支持 fill=url(#渐变)、feDropShadow 等滤镜,
        # 并保留透明背景(圆/异形外为透明而非白底)。系统字体回退在 Windows 上
        # 也能正确渲染中文。此前用 PyMuPDF,但 MuPDF 对 SVG 渐变会回退成黑色、
        # 对透明区会填白,已弃用。
        try:
            png_bytes = resvg_py.svg_to_bytes(svg_path=input_path, zoom=2.0)
            with open(output_path, 'wb') as f:
                f.write(png_bytes)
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
