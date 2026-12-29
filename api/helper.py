from io import BytesIO
from pathlib import Path
from fastapi import UploadFile, HTTPException
from fastapi.concurrency import run_in_threadpool
from docling.datamodel.base_models import DocumentStream
from docling.document_converter import DocumentConverter

class DocumentParser:
    SUPPORTED_EXTENSIONS = {".pdf", ".docx"}
    def __init__(self) -> None:
        self.converter = DocumentConverter()

    def __validate_file_type(self, filename: str|None) -> str:
        if filename is None:
            raise HTTPException(status_code=400, detail="No filename detected!!")
        ext = Path(filename).suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="Unsupported file type. Only PDF and DOCX are allowed.")   
        return filename
                 

    async def parse_document(self, uploaded_file: UploadFile) -> str:
        filename = self.__validate_file_type(uploaded_file.filename)
        raw_bytes = await uploaded_file.read()
        file_stream = BytesIO(raw_bytes)
        source = DocumentStream(name = filename, stream=file_stream)
        result = await run_in_threadpool(self.converter.convert, source)
        return result.document.export_to_markdown().strip()