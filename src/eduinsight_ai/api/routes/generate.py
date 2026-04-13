from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from eduinsight_ai.api.deps import GenerationServiceDep
from eduinsight_ai.domain.models import GenerationOutputModel

router = APIRouter(prefix="/generate", tags=["generation"])


class TopicsRequest(BaseModel):
    query: str
    filters: dict[str, object] = Field(default_factory=dict)


class CompetitionPlanRequest(BaseModel):
    title: str
    constraints: dict[str, object] = Field(default_factory=dict)


@router.post("/topics")
def generate_topics(body: TopicsRequest, service: GenerationServiceDep) -> dict[str, str]:
    request_id = service.enqueue_topics(body.model_dump())
    return {"generation_request_id": str(request_id)}


@router.post("/competition-plan")
def generate_competition_plan(
    body: CompetitionPlanRequest,
    service: GenerationServiceDep,
) -> dict[str, str]:
    request_id = service.enqueue_competition_plan(body.model_dump())
    return {"generation_request_id": str(request_id)}


@router.get("/{generation_request_id}")
def get_generation_status(generation_request_id: UUID, service: GenerationServiceDep) -> dict[str, object]:
    status = service.status(generation_request_id)
    if status is None:
        raise HTTPException(status_code=404, detail="Generation request not found")
    return status


@router.get("/{generation_request_id}/output", response_model=GenerationOutputModel)
def get_generation_output(
    generation_request_id: UUID,
    service: GenerationServiceDep,
) -> GenerationOutputModel:
    output = service.output(generation_request_id)
    if output is None:
        raise HTTPException(status_code=404, detail="Generation output not found")
    return output

