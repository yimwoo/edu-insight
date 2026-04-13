from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Protocol

import trafilatura

from eduinsight_ai.config.settings import get_settings
from eduinsight_ai.shared.utils import sha256_text

_WECHAT_CONTENT_RE = re.compile(
    r'id="js_content"[^>]*>(.*?)</div>\s*<script', re.DOTALL
)


@dataclass(slots=True)
class MarkdownDoc:
    text: str
    title: str | None = None


@dataclass(slots=True)
class Chunk:
    chunk_index: int
    text: str
    heading_path: str | None = None
    text_hash: str | None = None


class Processor(Protocol):
    def html_to_markdown(self, raw_html: str, title: str | None = None) -> MarkdownDoc: ...
    def chunk(self, markdown_doc: MarkdownDoc) -> list[Chunk]: ...


class ProcessingService:
    def __init__(self) -> None:
        self.settings = get_settings()

    @staticmethod
    def _extract_wechat_body(raw_html: str) -> str | None:
        """Extract the js_content region from WeChat mp article HTML."""
        m = _WECHAT_CONTENT_RE.search(raw_html)
        if m:
            return f"<html><body>{m.group(1)}</body></html>"
        return None

    def html_to_markdown(self, raw_html: str, title: str | None = None) -> MarkdownDoc:
        html = self._extract_wechat_body(raw_html) or raw_html
        extracted = trafilatura.extract(html, include_comments=False, include_tables=True)
        markdown_text = extracted or ""
        return MarkdownDoc(text=markdown_text, title=title)

    def chunk(self, markdown_doc: MarkdownDoc) -> list[Chunk]:
        # Deterministic fallback splitter until heading-aware chunker is implemented.
        max_len = self.settings.default_chunk_size
        overlap = max(0, self.settings.default_chunk_overlap)
        text = markdown_doc.text.strip()
        if not text:
            return []

        chunks: list[Chunk] = []
        start = 0
        idx = 0
        while start < len(text):
            end = min(len(text), start + max_len)
            chunk_text = text[start:end]
            chunks.append(
                Chunk(
                    chunk_index=idx,
                    text=chunk_text,
                    heading_path=None,
                    text_hash=sha256_text(chunk_text),
                )
            )
            if end == len(text):
                break
            start = max(0, end - overlap)
            idx += 1
        return chunks

