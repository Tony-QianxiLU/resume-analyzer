from dataclasses import dataclass

import pytest

from resume_analyzer.document_loader import read_uploaded_file


@dataclass
class FakeUpload:
    name: str
    payload: bytes

    def getvalue(self) -> bytes:
        return self.payload


def test_read_uploaded_text_file() -> None:
    upload = FakeUpload(name="resume.txt", payload=b"Resume text")

    assert read_uploaded_file(upload) == "Resume text"


def test_read_uploaded_file_rejects_empty_content() -> None:
    upload = FakeUpload(name="resume.txt", payload=b"")

    with pytest.raises(ValueError, match="empty"):
        read_uploaded_file(upload)
