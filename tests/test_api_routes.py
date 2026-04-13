from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from eduinsight_ai.api.main import app
from eduinsight_ai.tasks.pipeline import crawl_source
from eduinsight_ai.worker.celery_app import celery_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_healthz_returns_runtime_metadata(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "ok"
    assert body["app"]
    assert body["env"]
    assert datetime.fromisoformat(body["time"]).tzinfo is not None


def test_sources_placeholder_routes_support_crud_like_flow(client: TestClient) -> None:
    create_resp = client.post(
        "/sources",
        json={"type": "wechat_rsshub", "name": "source-for-tests", "config": {"feed": "x"}},
    )
    assert create_resp.status_code == 200
    source = create_resp.json()
    source_id = source["id"]
    assert UUID(source_id)
    assert source["enabled"] is True

    list_resp = client.get("/sources")
    assert list_resp.status_code == 200
    listed_ids = {item["id"] for item in list_resp.json()}
    assert source_id in listed_ids

    patch_resp = client.patch(f"/sources/{source_id}", json={"enabled": False, "config": {"feed": "y"}})
    assert patch_resp.status_code == 200
    patched = patch_resp.json()
    assert patched["enabled"] is False
    assert patched["config"] == {"feed": "y"}

    missing_resp = client.patch(f"/sources/{uuid4()}", json={"enabled": True})
    assert missing_resp.status_code == 404


def test_crawl_jobs_placeholder_routes_are_deterministic(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CELERY_TASK_ALWAYS_EAGER", "false")
    dispatched: list[dict[str, object]] = []

    def fake_send_task(name: str, args: list[str]) -> object:
        dispatched.append({"name": name, "args": args})
        return object()

    monkeypatch.setattr(celery_app, "send_task", fake_send_task)

    source_resp = client.post(
        "/sources",
        json={"type": "http_list", "name": "crawl-source", "config": {"seed_urls": []}},
    )
    source_id = source_resp.json()["id"]

    create_resp = client.post("/crawl-jobs", json={"source_id": source_id, "force": True})
    assert create_resp.status_code == 200
    run = create_resp.json()
    run_id = run["id"]
    assert run["status"] == "queued"
    assert run["stats"]["force"] is True
    assert run["stats"]["task_dispatched"] is True
    assert run["stats"]["dispatch_mode"] == "broker"

    assert len(dispatched) == 1
    assert dispatched[0]["name"] == "eduinsight.pipeline.crawl_source"
    assert dispatched[0]["args"] == [run_id]

    get_resp = client.get(f"/crawl-jobs/{run_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == run_id

    missing_resp = client.get(f"/crawl-jobs/{uuid4()}")
    assert missing_resp.status_code == 404


def test_crawl_jobs_run_eagerly_without_broker_by_default(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    applied: list[dict[str, object]] = []

    def fake_apply(*, args: list[str], throw: bool) -> object:
        applied.append({"args": args, "throw": throw})
        return object()

    def fail_send_task(*args: object, **kwargs: object) -> object:
        raise AssertionError("send_task should not be used in eager mode")

    monkeypatch.setattr(crawl_source, "apply", fake_apply)
    monkeypatch.setattr(celery_app, "send_task", fail_send_task)

    source_resp = client.post(
        "/sources",
        json={"type": "http_list", "name": "eager-source", "config": {"seed_urls": []}},
    )
    source_id = source_resp.json()["id"]

    create_resp = client.post("/crawl-jobs", json={"source_id": source_id})
    assert create_resp.status_code == 200
    run = create_resp.json()
    assert run["stats"]["task_dispatched"] is True
    assert run["stats"]["dispatch_mode"] == "eager"
    assert applied == [{"args": [run["id"]], "throw": True}]


def test_search_placeholder_route_returns_echo_shape(client: TestClient) -> None:
    response = client.post(
        "/search",
        json={"query": "teaching competition", "k": 3, "filters": {"category": "teaching_competition"}},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["query"] == "teaching competition"
    assert body["k"] == 3
    assert body["items"] == []


def test_generation_placeholder_routes_cover_status_and_output(client: TestClient) -> None:
    topics_resp = client.post("/generate/topics", json={"query": "AI teaching innovation", "filters": {}})
    assert topics_resp.status_code == 200
    request_id = topics_resp.json()["generation_request_id"]
    assert UUID(request_id)

    status_resp = client.get(f"/generate/{request_id}")
    assert status_resp.status_code == 200
    status = status_resp.json()
    assert status["id"] == request_id
    assert status["type"] == "topic"
    assert status["status"] == "succeeded"

    output_resp = client.get(f"/generate/{request_id}/output")
    assert output_resp.status_code == 200
    output = output_resp.json()
    assert output["request_id"] == request_id
    assert output["format"] == "md"
    assert isinstance(output["content"], str)
    assert output["citations"] == []

    plan_resp = client.post("/generate/competition-plan", json={"title": "Competition Plan V1"})
    assert plan_resp.status_code == 200
    plan_request_id = plan_resp.json()["generation_request_id"]
    plan_output_resp = client.get(f"/generate/{plan_request_id}/output")
    assert plan_output_resp.status_code == 200
    assert len(plan_output_resp.json()["content"]) > 0

    assert client.get(f"/generate/{uuid4()}").status_code == 404
    assert client.get(f"/generate/{uuid4()}/output").status_code == 404
