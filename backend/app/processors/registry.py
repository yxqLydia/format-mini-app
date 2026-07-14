from app.core.convert_engine import engine
from app.processors.markdown_processor import (
    MarkdownToWordProcessor,
    MarkdownToTxtProcessor,
    MarkdownToHtmlProcessor,
    MarkdownToPdfProcessor
)
from app.processors.pdf_processor import (
    PdfToWordProcessor,
    PdfToImageProcessor
)
from app.processors.word_processor import (
    WordToTxtProcessor,
    WordToPdfProcessor,
    DocToDocxProcessor
)
from app.processors.image_processor import (
    ImageToPdfProcessor,
    ImageCompressProcessor,
    SvgToPngProcessor
)


def register_all_processors():
    engine.register('md', 'docx', MarkdownToWordProcessor())
    engine.register('md', 'txt', MarkdownToTxtProcessor())
    engine.register('md', 'html', MarkdownToHtmlProcessor())
    engine.register('md', 'pdf', MarkdownToPdfProcessor())

    engine.register('pdf', 'docx', PdfToWordProcessor())
    engine.register('pdf', 'jpg', PdfToImageProcessor())
    engine.register('pdf', 'jpeg', PdfToImageProcessor())

    engine.register('docx', 'txt', WordToTxtProcessor())
    engine.register('docx', 'pdf', WordToPdfProcessor())

    engine.register('doc', 'docx', DocToDocxProcessor())

    engine.register('jpg', 'pdf', ImageToPdfProcessor())
    engine.register('jpeg', 'pdf', ImageToPdfProcessor())
    engine.register('png', 'pdf', ImageToPdfProcessor())

    engine.register('jpg', 'compressed', ImageCompressProcessor())
    engine.register('jpeg', 'compressed', ImageCompressProcessor())
    engine.register('png', 'compressed', ImageCompressProcessor())

    engine.register('svg', 'png', SvgToPngProcessor())
