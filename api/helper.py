from io import BytesIO
from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph
from docx.table import Table
from pypdf import PdfReader
from fastapi import UploadFile, HTTPException
# from fastapi.concurrency import run_in_threadpool
# from docling.document_converter import DocumentConverter
# from docling.datamodel.base_models import DocumentStream


class DocumentParser:
    SUPPORTED_EXTENSIONS = {".pdf", ".docx"}
    # def __init__(self) -> None:
    #     self.converter = DocumentConverter()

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
        full_file_text = ""

        if filename.lower().endswith(".pdf"):
            reader = PdfReader(file_stream)
            full_file_text = "\n".join(page.extract_text() or "" for page in reader.pages)

        if filename.lower().endswith(".docx"):
            document = Document(file_stream)
            docx_parts = []
            for block in document.iter_inner_content():
                if isinstance(block, Paragraph):
                    if block.text.strip():
                        docx_parts.append(block.text.strip())
                elif isinstance(block, Table):
                    for row in block.rows:
                        cells = [cell.text.strip() for cell in row.cells]
                        docx_parts.append("|".join(cells))
            full_file_text = "\n".join(docx_parts)


        # source = DocumentStream(name = filename, stream=file_stream)
        # result = await run_in_threadpool(self.converter.convert, source)
        if not full_file_text.strip():
            raise HTTPException(status_code=400, detail="Provided file is empty. Please attach a valid PDF or DOCX.")
        return full_file_text