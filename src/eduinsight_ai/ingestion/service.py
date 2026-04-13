from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID

import feedparser
import httpx

from eduinsight_ai.shared.utils import sha256_text


@dataclass(slots=True)
class RemoteItem:
    external_id: str
    title: str
    url: str
    publish_time: datetime | None = None


@dataclass(slots=True)
class RawContent:
    external_id: str
    title: str
    url: str
    text: str
    publish_time: datetime | None = None


class SourceConnector(Protocol):
    def list_items(self, since: datetime | None = None) -> list[RemoteItem]: ...
    def fetch(self, item: RemoteItem) -> RawContent: ...


class RSSFeedConnector:
    """Feed-boundary ingestion connector for Wechat2RSS/RSSHub style feeds."""

    def __init__(self, feed_url: str, timeout_seconds: float = 20.0) -> None:
        self.feed_url = feed_url
        self.timeout_seconds = timeout_seconds

    def list_items(self, since: datetime | None = None) -> list[RemoteItem]:
        feed = feedparser.parse(self.feed_url)
        items: list[RemoteItem] = []
        for entry in feed.entries:
            external_id = entry.get("id") or entry.get("link") or entry.get("title")
            if not external_id:
                continue
            item = RemoteItem(
                external_id=str(external_id),
                title=str(entry.get("title", "")),
                url=str(entry.get("link", "")),
            )
            if item.url:
                items.append(item)
        return items

    def fetch(self, item: RemoteItem) -> RawContent:
        with httpx.Client(timeout=self.timeout_seconds, follow_redirects=True) as client:
            response = client.get(item.url)
            response.raise_for_status()
        return RawContent(
            external_id=item.external_id,
            title=item.title,
            url=item.url,
            text=response.text,
            publish_time=item.publish_time,
        )


class IngestionService:
    """Phase-1 scaffold service for crawl orchestration (implementation deferred)."""

    def __init__(self, connector: SourceConnector) -> None:
        self.connector = connector

    def crawl_source(self, source_id: UUID, since: datetime | None = None) -> dict[str, object]:
        items = self.connector.list_items(since=since)
        return {
            "source_id": str(source_id),
            "discovered_items": len(items),
            "status": "stub",
            "todo": "Persist raw artifacts and document upsert by content_hash.",
        }

    @staticmethod
    def content_hash(raw_text: str) -> str:
        return sha256_text(raw_text)

