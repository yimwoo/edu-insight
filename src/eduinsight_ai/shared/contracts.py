from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID


@dataclass(slots=True)
class CitationRef:
    chunk_id: UUID
    document_id: UUID
    quote: str
    source_url: str | None = None


@dataclass(slots=True)
class TaskResult:
    status: str
    message: str
    payload: dict[str, object] | None = None


class Clock(Protocol):
    def utcnow(self) -> datetime: ...

