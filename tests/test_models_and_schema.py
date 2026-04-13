from __future__ import annotations

import pytest
from pydantic import ValidationError

from eduinsight_ai.domain.models import GenerationRequestModel, GenerationStatus, GenerationType, SearchFilters, SearchRequest
from eduinsight_ai.extraction.schema import CompetitionFit, TeachingExtractionV1


def test_search_request_k_accepts_defined_bounds() -> None:
    assert SearchRequest(query="q", k=1).k == 1
    assert SearchRequest(query="q", k=50).k == 50


def test_search_request_k_rejects_out_of_bounds_values() -> None:
    with pytest.raises(ValidationError):
        SearchRequest(query="q", k=0)
    with pytest.raises(ValidationError):
        SearchRequest(query="q", k=51)


def test_search_filters_default_lists_are_not_shared() -> None:
    first = SearchFilters()
    second = SearchFilters()
    first.tags.append("undergrad")
    assert second.tags == []


def test_teaching_extraction_schema_defaults_and_required_fields() -> None:
    model = TeachingExtractionV1(
        doc_id="doc-1",
        source="wechat",
        title="sample",
        competition_fit=CompetitionFit(is_fit=True, reason="Has enough evidence"),
        citations=[{"quote": "evidence snippet", "chunk_id": "chunk-1"}],
    )
    assert model.category == "other"
    assert model.citations[0].chunk_id == "chunk-1"

    with pytest.raises(ValidationError):
        TeachingExtractionV1(
            doc_id="doc-2",
            source="wechat",
            title="missing-competition-fit",
        )


def test_generation_request_uses_dedicated_generation_status() -> None:
    model = GenerationRequestModel(
        id="9f5da4b4-855c-43df-a2a3-5c599a7f3be0",
        type=GenerationType.TOPICS,
        input={"query": "ai teaching"},
        status=GenerationStatus.SUCCEEDED,
    )

    assert model.status == GenerationStatus.SUCCEEDED
