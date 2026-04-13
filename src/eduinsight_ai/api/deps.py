from __future__ import annotations

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import Depends

import json

from eduinsight_ai.agent.research_agent import LLMResearchAgent
from eduinsight_ai.config.settings import Settings, get_settings
from eduinsight_ai.domain.models import (
    CrawlRunModel,
    CrawlRunStatus,
    GenerationOutputModel,
    GenerationRequestModel,
    GenerationStatus,
    GenerationType,
    SearchRequest,
    SourceModel,
)
from eduinsight_ai.rag.retriever import StubRetriever
from eduinsight_ai.services.interfaces import CrawlJobService, GenerationService, SearchService, SourceService
from eduinsight_ai.shared.utils import new_id, utc_now
from eduinsight_ai.worker.celery_app import celery_app


class InMemorySourceService(SourceService):
    def __init__(self) -> None:
        self._items: dict[UUID, SourceModel] = {}

    def create(self, source_type: str, name: str, config: dict[str, object]) -> SourceModel:
        now = utc_now()
        model = SourceModel(
            id=new_id(),
            type=source_type,
            name=name,
            config=config,
            enabled=True,
            created_at=now,
            updated_at=now,
        )
        self._items[model.id] = model
        return model

    def list(self) -> list[SourceModel]:
        return list(self._items.values())

    def update(
        self,
        source_id: UUID,
        enabled: bool | None,
        config: dict[str, object] | None,
    ) -> SourceModel | None:
        current = self._items.get(source_id)
        if current is None:
            return None
        if enabled is not None:
            current.enabled = enabled
        if config is not None:
            current.config = config
        current.updated_at = utc_now()
        return current


class InMemoryCrawlJobService(CrawlJobService):
    def __init__(self) -> None:
        self._items: dict[UUID, CrawlRunModel] = {}

    def _dispatch_crawl_task(self, crawl_run_id: UUID) -> None:
        settings = get_settings()
        task_name = "eduinsight.pipeline.crawl_source"
        if settings.celery_task_always_eager:
            from eduinsight_ai.tasks.pipeline import crawl_source

            crawl_source.apply(args=[str(crawl_run_id)], throw=True)
            return
        celery_app.send_task(task_name, args=[str(crawl_run_id)])

    def enqueue(self, source_id: UUID, since: datetime | None, force: bool = False) -> CrawlRunModel:
        run = CrawlRunModel(
            id=new_id(),
            source_id=source_id,
            since=since,
            status=CrawlRunStatus.QUEUED,
            stats={"force": force},
        )
        self._items[run.id] = run
        try:
            self._dispatch_crawl_task(run.id)
            run.stats["task_dispatched"] = True
            run.stats["dispatch_mode"] = "eager" if get_settings().celery_task_always_eager else "broker"
        except Exception as exc:  # pragma: no cover - defensive fallback for local startup
            run.stats["task_dispatched"] = False
            run.stats["dispatch_error"] = str(exc)
        return run

    def get(self, crawl_run_id: UUID) -> CrawlRunModel | None:
        return self._items.get(crawl_run_id)


class StubSearchService(SearchService):
    def __init__(self) -> None:
        self.retriever = StubRetriever()

    def search(self, request: SearchRequest) -> list[dict[str, object]]:
        return self.retriever.search(request.query, request.filters, request.k)


class InMemoryGenerationService(GenerationService):
    def __init__(self) -> None:
        self.retriever = StubRetriever()
        self.agent = LLMResearchAgent(self.retriever)
        self._requests: dict[UUID, GenerationRequestModel] = {}
        self._outputs: dict[UUID, GenerationOutputModel] = {}

    def enqueue_topics(self, payload: dict[str, object]) -> UUID:
        request_id = new_id()
        self._requests[request_id] = GenerationRequestModel(
            id=request_id,
            type=GenerationType.TOPICS,
            input=payload,
            status=GenerationStatus.SUCCEEDED,
        )
        result = self.agent.generate_topics(payload)
        topics = result.get("topics", [])
        # Format topics as readable Markdown
        lines = ["# 研究主题建议\n"]
        for i, t in enumerate(topics, 1):
            lines.append(f"## {i}. {t.get('title', '')}")
            lines.append(t.get("description", ""))
            if t.get("relevance"):
                lines.append(f"\n**关联说明**: {t['relevance']}")
            lines.append("")
        self._outputs[request_id] = GenerationOutputModel(
            request_id=request_id,
            content="\n".join(lines),
            citations=[],
        )
        return request_id

    def enqueue_competition_plan(self, payload: dict[str, object]) -> UUID:
        request_id = new_id()
        self._requests[request_id] = GenerationRequestModel(
            id=request_id,
            type=GenerationType.COMPETITION_PLAN,
            input=payload,
            status=GenerationStatus.SUCCEEDED,
        )
        result = self.agent.generate_competition_plan(payload)
        self._outputs[request_id] = GenerationOutputModel(
            request_id=request_id,
            content=str(result.get("content", "")),
            citations=[],
        )
        return request_id

    def status(self, generation_request_id: UUID) -> dict[str, object] | None:
        item = self._requests.get(generation_request_id)
        if item is None:
            return None
        return {
            "id": str(item.id),
            "type": item.type,
            "status": item.status,
            "updated_at": utc_now().isoformat(),
        }

    def output(self, generation_request_id: UUID) -> GenerationOutputModel | None:
        return self._outputs.get(generation_request_id)

_sources = InMemorySourceService()
_crawls = InMemoryCrawlJobService()
_search = StubSearchService()
_generation = InMemoryGenerationService()


def get_runtime_settings() -> Settings:
    return get_settings()


def get_source_service() -> SourceService:
    return _sources


def get_crawl_service() -> CrawlJobService:
    return _crawls


def get_search_service() -> SearchService:
    return _search


def get_generation_service() -> GenerationService:
    return _generation


SettingsDep = Annotated[Settings, Depends(get_runtime_settings)]
SourceServiceDep = Annotated[SourceService, Depends(get_source_service)]
CrawlServiceDep = Annotated[CrawlJobService, Depends(get_crawl_service)]
SearchServiceDep = Annotated[SearchService, Depends(get_search_service)]
GenerationServiceDep = Annotated[GenerationService, Depends(get_generation_service)]
