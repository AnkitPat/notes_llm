from __future__ import annotations

from io import BytesIO
from typing import Callable, Optional

import httpx
from bs4 import BeautifulSoup
from docx import Document as DocxDocument
from pypdf import PdfReader

from app.storage.b2 import b2_file_name_from_stored_content


FetchHtml = Callable[[str], str]


def strip_html(html: str) -> str:
    soup = BeautifulSoup(html or "", "html.parser")
    return " ".join(soup.get_text(" ").split())


def extract_note_text(content: Optional[str]) -> str:
    if not content:
        return ""
    return strip_html(content)


def extract_document_text(filename: str, data: bytes) -> str:
    lower_name = (filename or "").lower()
    if lower_name.endswith(".pdf"):
        reader = PdfReader(BytesIO(data))
        pages = [page.extract_text() or "" for page in reader.pages]
        return " ".join(" ".join(pages).split())
    if lower_name.endswith(".docx"):
        document = DocxDocument(BytesIO(data))
        paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text]
        return " ".join(" ".join(paragraphs).split())
    return data.decode("utf-8", errors="replace").strip()


def default_fetch_html(url: str) -> str:
    response = httpx.get(url, timeout=10.0, follow_redirects=True)
    response.raise_for_status()
    return response.text


def extract_link_text(url: str, name: str, fetch_html: Optional[FetchHtml] = None) -> str:
    fetcher = fetch_html or default_fetch_html
    try:
        html = fetcher(url)
        text = strip_html(html)
        if text:
            return text
    except Exception:
        pass
    return f"{name} {url}".strip()


def extract_resource_text(
    resource: dict,
    storage=None,
    fetch_html: Optional[FetchHtml] = None,
) -> str:
    resource_type = resource.get("type")
    name = resource.get("name") or ""
    if resource_type in ("Note", "text"):
        return extract_note_text(resource.get("content"))
    if resource_type == "Link":
        return extract_link_text(resource.get("link") or "", name, fetch_html=fetch_html)
    if resource_type in ("Document", "PDF"):
        if storage is None:
            raise RuntimeError("Storage is required to extract document text")
        file_path = b2_file_name_from_stored_content(resource.get("content") or "")
        data = storage.download_file(file_path)
        filename = name or file_path
        return extract_document_text(filename, data)
    return extract_note_text(resource.get("content")) or name
