from __future__ import annotations

from dataclasses import asdict
from uuid import UUID

from eduinsight_ai.shared.contracts import TaskResult
from eduinsight_ai.worker.celery_app import celery_app


@celery_app.task(name="eduinsight.pipeline.crawl_source")
def crawl_source(crawl_run_id: str) -> dict[str, object]:
    result = TaskResult(
        status="stub",
        message="crawl_source scaffolded; connector execution TODO.",
        payload={"crawl_run_id": crawl_run_id},
    )
    return asdict(result)


@celery_app.task(name="eduinsight.pipeline.process_document")
def process_document(document_id: str) -> dict[str, object]:
    result = TaskResult(
        status="stub",
        message="process_document scaffolded; trafilatura/chunk persistence TODO.",
        payload={"document_id": document_id},
    )
    return asdict(result)


@celery_app.task(name="eduinsight.pipeline.extract_document")
def extract_document(document_id: str) -> dict[str, object]:
    result = TaskResult(
        status="stub",
        message="extract_document scaffolded; LLM schema extraction TODO.",
        payload={"document_id": document_id},
    )
    return asdict(result)


@celery_app.task(name="eduinsight.pipeline.index_document")
def index_document(document_id: str) -> dict[str, object]:
    result = TaskResult(
        status="stub",
        message="index_document scaffolded; embedding/index upsert TODO.",
        payload={"document_id": document_id},
    )
    return asdict(result)


@celery_app.task(name="eduinsight.pipeline.run_generation")
def run_generation(generation_request_id: str) -> dict[str, object]:
    result = TaskResult(
        status="stub",
        message="run_generation scaffolded; grounded generation TODO.",
        payload={"generation_request_id": generation_request_id},
    )
    return asdict(result)


def parse_task_id(value: str) -> UUID:
    return UUID(value)
