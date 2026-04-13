from __future__ import annotations

from datetime import datetime
from typing import Protocol
from uuid import UUID

from eduinsight_ai.domain.models import (
    CrawlRunModel,
    GenerationOutputModel,
    SearchRequest,
    SourceModel,
)


class SourceService(Protocol):
    def create(self, source_type: str, name: str, config: dict[str, object]) -> SourceModel: ...
    def list(self) -> list[SourceModel]: ...
    def update(self, source_id: UUID, enabled: bool | None, config: dict[str, object] | None) -> SourceModel | None: ...


class CrawlJobService(Protocol):
    def enqueue(self, source_id: UUID, since: datetime | None, force: bool = False) -> CrawlRunModel: ...
    def get(self, crawl_run_id: UUID) -> CrawlRunModel | None: ...


class SearchService(Protocol):
    def search(self, request: SearchRequest) -> list[dict[str, object]]: ...


class GenerationService(Protocol):
    def enqueue_topics(self, payload: dict[str, object]) -> UUID: ...
    def enqueue_competition_plan(self, payload: dict[str, object]) -> UUID: ...
    def status(self, generation_request_id: UUID) -> dict[str, object] | None: ...
    def output(self, generation_request_id: UUID) -> GenerationOutputModel | None: ...

