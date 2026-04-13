from __future__ import annotations

from fastapi import APIRouter

from eduinsight_ai.api.deps import SearchServiceDep
from eduinsight_ai.domain.models import SearchRequest

router = APIRouter(tags=["search"])


@router.post("/search")
def search(body: SearchRequest, service: SearchServiceDep) -> dict[str, object]:
    items = service.search(body)
    return {"query": body.query, "k": body.k, "items": items}

