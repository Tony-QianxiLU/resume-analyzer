from __future__ import annotations

from io import BytesIO
from typing import Protocol

from pypdf import PdfReader
from pypdf.errors import PdfReadError


class UploadedFileLike(Protocol):
    name: str

    def getvalue(self) -> bytes:
        ...


def read_uploaded_file(uploaded_file: UploadedFileLike) -> str:
    filename = uploaded_file.name.strip()
    if not filename:
        raise ValueError("Uploaded file must have a filename")

    data = uploaded_file.getvalue()
    if not data:
        raise ValueError("Uploaded file is empty")

    if filename.lower().endswith(".pdf"):
        return _read_pdf(data)

    text = data.decode("utf-8", errors="ignore").strip()
    if not text:
        raise ValueError("Uploaded file did not contain readable text")
    return text


def _read_pdf(data: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(data))
    except PdfReadError as error:
        raise ValueError("Could not read PDF content") from error

    text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    if not text:
        raise ValueError("PDF did not contain extractable text")
    return text
