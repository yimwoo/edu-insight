from __future__ import annotations

import os
from typing import Any

import httpx


class EduInsightClient:
    """Thin wrapper around the EduInsight FastAPI."""

    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = (base_url or os.getenv("EDUINSIGHT_API_URL", "http://localhost:8000")).rstrip("/")

    def health(self) -> dict[str, Any]:
        resp = httpx.get(f"{self.base_url}/healthz", timeout=10)
        resp.raise_for_status()
        return resp.json()

    def generate_topics(self, query: str, filters: dict[str, Any] | None = None) -> str:
        resp = httpx.post(
            f"{self.base_url}/generate/topics",
            json={"query": query, "filters": filters or {}},
            timeout=120,
        )
        resp.raise_for_status()
        request_id = resp.json()["generation_request_id"]
        return self._get_output_content(request_id)

    def generate_competition_plan(
        self, title: str, constraints: dict[str, Any] | None = None
    ) -> str:
        resp = httpx.post(
            f"{self.base_url}/generate/competition-plan",
            json={"title": title, "constraints": constraints or {}},
            timeout=120,
        )
        resp.raise_for_status()
        request_id = resp.json()["generation_request_id"]
        return self._get_output_content(request_id)

    def _get_output_content(self, request_id: str) -> str:
        resp = httpx.get(f"{self.base_url}/generate/{request_id}/output", timeout=30)
        resp.raise_for_status()
        return resp.json().get("content", "")
