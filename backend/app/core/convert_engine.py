from typing import Dict, Callable, Optional
from abc import ABC, abstractmethod
import os


class BaseProcessor(ABC):
    @abstractmethod
    def convert(self, input_path: str, output_path: str) -> bool:
        pass

    @abstractmethod
    def validate_input(self, input_path: str) -> bool:
        pass


class ConvertEngine:
    def __init__(self):
        self.registry: Dict[tuple, BaseProcessor] = {}

    def register(self, source_format: str, target_format: str, processor: BaseProcessor):
        key = (source_format.lower(), target_format.lower())
        self.registry[key] = processor

    def get_processor(self, source_format: str, target_format: str) -> Optional[BaseProcessor]:
        key = (source_format.lower(), target_format.lower())
        return self.registry.get(key)

    def is_supported(self, source_format: str, target_format: str) -> bool:
        return self.get_processor(source_format, target_format) is not None

    def convert(
        self,
        source_format: str,
        target_format: str,
        input_path: str,
        output_path: str
    ) -> tuple[bool, Optional[str]]:
        processor = self.get_processor(source_format, target_format)
        
        if not processor:
            return False, f"不支持的转换类型: {source_format} → {target_format}"

        if not os.path.exists(input_path):
            return False, "源文件不存在"

        if not processor.validate_input(input_path):
            return False, "源文件格式验证失败"

        try:
            success = processor.convert(input_path, output_path)
            if success:
                return True, None
            else:
                return False, "转换失败"
        except Exception as e:
            return False, f"转换异常: {str(e)}"

    def get_supported_conversions(self) -> list:
        return [
            {"source": src, "target": tgt}
            for src, tgt in self.registry.keys()
        ]


engine = ConvertEngine()
