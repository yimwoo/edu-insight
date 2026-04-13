from __future__ import annotations

from uuid import uuid4

import pytest

from eduinsight_ai.tasks.pipeline import (
    crawl_source,
    extract_document,
    index_document,
    parse_task_id,
    process_document,
    run_generation,
)
from eduinsight_ai.worker.celery_app import celery_app

EXPECTED_TASK_NAMES = [
    "eduinsight.pipeline.crawl_source",
    "eduinsight.pipeline.process_document",
    "eduinsight.pipeline.extract_document",
    "eduinsight.pipeline.index_document",
    "eduinsight.pipeline.run_generation",
]


def test_celery_app_core_configuration() -> None:
    assert celery_app.main == "eduinsight_ai"
    assert celery_app.conf.task_default_queue == "eduinsight.default"
    assert celery_app.conf.task_serializer == "json"
    assert celery_app.conf.result_serializer == "json"
    assert "eduinsight_ai.tasks.pipeline" in tuple(celery_app.conf.include)


def test_pipeline_tasks_are_registered() -> None:
    for task_name in EXPECTED_TASK_NAMES:
        assert task_name in celery_app.tasks


def test_pipeline_task_contract_payload_shape() -> None:
    crawl_run_id = str(uuid4())
    document_id = str(uuid4())
    generation_request_id = str(uuid4())

    crawl_result = crawl_source(crawl_run_id)
    process_result = process_document(document_id)
    extract_result = extract_document(document_id)
    index_result = index_document(document_id)
    generation_result = run_generation(generation_request_id)

    assert crawl_result["status"] == "stub"
    assert crawl_result["payload"]["crawl_run_id"] == crawl_run_id
    assert process_result["payload"]["document_id"] == document_id
    assert extract_result["payload"]["document_id"] == document_id
    assert index_result["payload"]["document_id"] == document_id
    assert generation_result["payload"]["generation_request_id"] == generation_request_id


def test_parse_task_id_validates_uuid_input() -> None:
    value = str(uuid4())
    assert str(parse_task_id(value)) == value

    with pytest.raises(ValueError):
        parse_task_id("not-a-uuid")
