from __future__ import annotations

from typing import Protocol

from opensearchpy import OpenSearch

from eduinsight_ai.config.settings import get_settings


def get_opensearch_client() -> OpenSearch:
    settings = get_settings()
    return OpenSearch(hosts=[settings.opensearch_url], timeout=10)


class ChunkIndexer(Protocol):
    def upsert(self, chunks: list[dict[str, object]], embeddings: list[list[float]]) -> None: ...
    def delete_by_document(self, document_id: str) -> None: ...


class OpenSearchIndexManager:
    def __init__(self, index_name: str | None = None) -> None:
        settings = get_settings()
        self.client = get_opensearch_client()
        self.index_name = index_name or settings.opensearch_index

    def ensure_index(self) -> dict[str, object]:
        # TODO: add full mapping and search pipeline for hybrid retrieval.
        return {"index": self.index_name, "status": "stub"}

