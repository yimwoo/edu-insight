from __future__ import annotations

from pydantic import BaseModel, Field


class CompetitionFit(BaseModel):
    is_fit: bool
    reason: str


class ExtractionCitation(BaseModel):
    quote: str
    chunk_id: str


class TeachingExtractionV1(BaseModel):
    """Minimal schema used by Phase 1 batch extraction."""

    doc_id: str
    source: str
    title: str
    publish_time: str | None = None
    category: str = "other"
    subtype: str | None = None
    domain_subject: list[str] = Field(default_factory=list)
    education_level: list[str] = Field(default_factory=list)
    methods: list[str] = Field(default_factory=list)
    innovation: list[str] = Field(default_factory=list)
    evaluation: list[str] = Field(default_factory=list)
    artifacts: list[str] = Field(default_factory=list)
    competition_fit: CompetitionFit
    tags: list[str] = Field(default_factory=list)
    citations: list[ExtractionCitation] = Field(default_factory=list)

