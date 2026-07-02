from __future__ import annotations
import io
import os
import re
import requests
from typing import List, Dict, Any
from bs4 import BeautifulSoup
import PyPDF2
from docx import Document

SUPPORTED_TEXT_EXTS = {".txt", ".md"}
SUPPORTED_PDF = {".pdf"}
SUPPORTED_DOCX = {".docx"}

def _ext(path: str) -> str:
    return os.path.splitext(path)[1].lower()

def parse_txt_or_md(raw: bytes) -> str:
    try:
        return raw.decode("utf-8", errors="ignore")
    except Exception:
        return raw.decode(errors="ignore")

def parse_pdf(raw: bytes) -> str:
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(raw))
        pages = [p.extract_text() or "" for p in reader.pages]
        return "\n".join(pages)
    except Exception:
        return ""

def parse_docx(raw: bytes) -> str:
    try:
        bio = io.BytesIO(raw)
        doc = Document(bio)
        return "\n".join(p.text for p in doc.paragraphs)
    except Exception:
        return ""

def scrape_url(url: str) -> dict:
    """Return {'text': ..., 'meta': {'source': url, 'title': ...}}"""
    try:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        html = resp.text
        soup = BeautifulSoup(html, "lxml")
        # Basic readability-ish extraction
        title = (soup.title.string.strip() if soup.title and soup.title.string else url)
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        text = soup.get_text(separator="\n")
        # Collapse excessive whitespace
        text = re.sub(r"\n\s*\n+", "\n\n", text).strip()
        return {"text": text, "meta": {"source": url, "title": title}}
    except Exception:
        return {"text": "", "meta": {"source": url, "title": url}}

def normalize_docs_from_uploads(files: List[dict], texts: List[str], urls: List[str]) -> List[dict]:
    """
    files: [{'filename': str, 'raw': bytes}]
    texts: raw text strings
    urls:  list of http(s) URLs to scrape
    Returns: list of dicts with keys: 'text', 'source', 'title'
    """
    out: List[dict] = []

    # texts
    for t in texts or []:
        t = (t or "").strip()
        if t:
            out.append({"text": t, "source": "inline:text", "title": "Pasted Text"})

    # files
    for f in files or []:
        name = f.get("filename") or "upload"
        raw: bytes = f.get("raw") or b""
        ext = _ext(name)
        content = ""
        if ext in SUPPORTED_TEXT_EXTS:
            content = parse_txt_or_md(raw)
        elif ext in SUPPORTED_PDF:
            content = parse_pdf(raw)
        elif ext in SUPPORTED_DOCX:
            content = parse_docx(raw)
        else:
            continue
        content = (content or "").strip()
        if content:
            out.append({"text": content, "source": f"file:{name}", "title": name})

    # urls
    for u in urls or []:
        u = (u or "").strip()
        if not u:
            continue
        if not u.startswith("http"):
            continue
        scraped = scrape_url(u)
        if scraped["text"]:
            out.append({"text": scraped["text"], "source": scraped["meta"]["source"], "title": scraped["meta"]["title"]})

    return out
