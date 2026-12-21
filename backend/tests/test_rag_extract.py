from io import BytesIO
from unittest.mock import MagicMock

from docx import Document as DocxDocument
from pypdf import PdfWriter

from app.rag.extract import (
    extract_document_text,
    extract_link_text,
    extract_note_text,
    extract_resource_text,
    strip_html,
)


def test_strip_html_removes_tags_and_keeps_text():
    html = "<p>Hello <strong>world</strong></p>"
    assert strip_html(html) == "Hello world"


def test_extract_note_text_strips_html():
    assert extract_note_text("<h1>Title</h1><p>Body text</p>") == "Title Body text"


def test_extract_note_text_handles_empty():
    assert extract_note_text(None) == ""
    assert extract_note_text("") == ""


def test_extract_txt_document():
    assert extract_document_text("notes.txt", b"plain file text") == "plain file text"


def test_extract_pdf_document():
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    buffer = BytesIO()
    writer.write(buffer)
    text = extract_document_text("blank.pdf", buffer.getvalue())
    assert isinstance(text, str)


def test_extract_docx_document():
    document = DocxDocument()
    document.add_paragraph("Docx paragraph")
    buffer = BytesIO()
    document.save(buffer)
    assert "Docx paragraph" in extract_document_text("file.docx", buffer.getvalue())


def test_extract_link_text_uses_fetched_html():
    def fake_fetch(url: str) -> str:
        assert url == "https://example.com"
        return "<html><body><p>Fetched page</p></body></html>"

    assert extract_link_text("https://example.com", "Example", fetch_html=fake_fetch) == "Fetched page"


def test_extract_link_text_falls_back_to_name_and_url():
    def failing_fetch(url: str) -> str:
        raise RuntimeError("blocked")

    text = extract_link_text("https://example.com/a", "Example Link", fetch_html=failing_fetch)
    assert "Example Link" in text
    assert "https://example.com/a" in text


def test_extract_resource_text_for_note():
    resource = {"type": "Note", "name": "N", "content": "<p>Note body</p>"}
    assert extract_resource_text(resource) == "Note body"


def test_extract_resource_text_for_document_downloads_from_storage():
    storage = MagicMock()
    storage.download_file.return_value = b"hello from file"
    resource = {
        "type": "Document",
        "name": "notes.txt",
        "content": "user@example.com/notes.txt",
    }
    assert extract_resource_text(resource, storage=storage) == "hello from file"
    storage.download_file.assert_called_once_with("user@example.com/notes.txt")


def test_extract_resource_text_for_link():
    resource = {"type": "Link", "name": "Example", "link": "https://example.com"}

    def fake_fetch(url: str) -> str:
        return "<p>Link body</p>"

    assert extract_resource_text(resource, fetch_html=fake_fetch) == "Link body"
