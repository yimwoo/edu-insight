from __future__ import annotations

from typing import Protocol

from eduinsight_ai.domain.models import SearchFilters


class Retriever(Protocol):
    def search(self, query: str, filters: SearchFilters, k: int) -> list[dict[str, object]]: ...


class StubRetriever:
    """
    Placeholder retriever.

    TODO:
    - implement OpenSearch hybrid query (BM25 + vector),
    - expose ranking evidence and chunk-level metadata for traceability.
    """

    def search(self, query: str, filters: SearchFilters, k: int) -> list[dict[str, object]]:
        _ = query, filters, k
        return []

