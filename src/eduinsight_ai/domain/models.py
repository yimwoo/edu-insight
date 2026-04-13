from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from uuid import UUID

from pydantic import BaseModel, Field


class CrawlRunStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    PARTIAL = "partial"


class DocumentStatus(StrEnum):
    RAW = "raw"
    PROCESSED = "processed"
    EXTRACTED = "extracted"
    INDEXED = "indexed"


class GenerationType(StrEnum):
    TOPICS = "topic"
    COMPETITION_PLAN = "competition_plan"


class GenerationStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class SourceModel(BaseModel):
    id: UUID
    type: str
    name: str
    enabled: bool = True
    config: dict[str, object] = Field(default_factory=dict)
    created_at: datetime | None = None
    updated_at: datetime | None = None


class CrawlRunModel(BaseModel):
    id: UUID
    source_id: UUID
    status: CrawlRunStatus = CrawlRunStatus.QUEUED
    since: datetime | None = None
    stats: dict[str, object] = Field(default_factory=dict)
    error: str | None = None


class ChunkModel(BaseModel):
    id: UUID
    document_id: UUID
    chunk_index: int
    text: str
    heading_path: str | None = None
    token_count: int | None = None
    text_hash: str


class SearchFilters(BaseModel):
    category: str | None = None
    subtype: str | None = None
    tags: list[str] = Field(default_factory=list)
    source_name: str | None = None
    publish_time_from: datetime | None = None
    publish_time_to: datetime | None = None


class SearchRequest(BaseModel):
    query: str
    filters: SearchFilters = Field(default_factory=SearchFilters)
    k: int = Field(default=10, ge=1, le=50)


class CitationModel(BaseModel):
    chunk_id: UUID
    document_id: UUID
    quote: str
    url: str | None = None


class GenerationRequestModel(BaseModel):
    id: UUID
    type: GenerationType
    input: dict[str, object] = Field(default_factory=dict)
    status: GenerationStatus = GenerationStatus.QUEUED


class GenerationOutputModel(BaseModel):
    request_id: UUID
    format: str = "md"
    content: str
    citations: list[CitationModel] = Field(default_factory=list)
