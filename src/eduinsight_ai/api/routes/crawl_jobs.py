from __future__ import annotations

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from eduinsight_ai.api.deps import CrawlServiceDep
from eduinsight_ai.domain.models import CrawlRunModel

router = APIRouter(prefix="/crawl-jobs", tags=["crawl-jobs"])


class CreateCrawlJobBody(BaseModel):
    source_id: UUID
    since: datetime | None = None
    force: bool = False


@router.post("", response_model=CrawlRunModel)
def create_crawl_job(body: CreateCrawlJobBody, service: CrawlServiceDep) -> CrawlRunModel:
    return service.enqueue(source_id=body.source_id, since=body.since, force=body.force)


@router.get("/{crawl_run_id}", response_model=CrawlRunModel)
def get_crawl_job(crawl_run_id: UUID, service: CrawlServiceDep) -> CrawlRunModel:
    run = service.get(crawl_run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Crawl run not found")
    return run

