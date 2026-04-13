from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

import httpx


class WeWeClient:
    """Thin wrapper around the WeWe-RSS trpc API."""

    def __init__(
        self,
        base_url: str | None = None,
        auth_code: str | None = None,
    ) -> None:
        self.base_url = (base_url or os.getenv("WEWE_RSS_URL", "http://localhost:4000")).rstrip("/")
        self.auth_code = auth_code or os.getenv("WEWE_RSS_AUTH_CODE", "eduinsight123")

    def _headers(self) -> dict[str, str]:
        return {"Authorization": self.auth_code}

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{self.base_url}/trpc/{path}"
        resp = httpx.get(url, headers=self._headers(), params=params, timeout=30)
        resp.raise_for_status()
        return resp.json().get("result", {}).get("data")

    def _post(self, path: str, data: dict[str, Any] | None = None) -> Any:
        url = f"{self.base_url}/trpc/{path}"
        resp = httpx.post(url, headers=self._headers(), json=data or {}, timeout=30)
        resp.raise_for_status()
        return resp.json().get("result", {}).get("data")

    # -- Feeds --

    def list_feeds(self) -> list[dict[str, Any]]:
        data = self._get("feed.list", params={"input": "{}"})
        return data.get("items", []) if data else []

    def add_feed(self, mp_info: dict[str, Any]) -> dict[str, Any]:
        return self._post("feed.add", {
            "id": mp_info["id"],
            "mpName": mp_info["name"],
            "mpCover": mp_info.get("cover", ""),
            "mpIntro": mp_info.get("intro", ""),
            "updateTime": mp_info.get("updateTime", 0),
        })

    def delete_feed(self, feed_id: str) -> None:
        self._post("feed.delete", {"id": feed_id})

    def refresh_feed(self, feed_id: str) -> None:
        self._post("feed.refreshArticles", {"id": feed_id})

    # -- Platform --

    def get_mp_info(self, article_url: str) -> list[dict[str, Any]]:
        return self._post("platform.getMpInfo", {"wxsLink": article_url}) or []

    # -- Articles --

    def list_articles(
        self, mp_id: str | None = None, page: int = 1, page_size: int = 20
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"page": page, "pageSize": page_size}
        if mp_id:
            params["mpId"] = mp_id
        import json
        data = self._get("article.list", params={"input": json.dumps(params)})
        return data.get("items", []) if data else []

    # -- Feed content --

    def get_feed_atom(self, mp_id: str) -> str:
        url = f"{self.base_url}/feeds/{mp_id}.atom"
        resp = httpx.get(url, timeout=30)
        resp.raise_for_status()
        return resp.text

    # -- Helpers --

    @staticmethod
    def format_time(ts: int | None) -> str:
        if not ts:
            return "-"
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")
