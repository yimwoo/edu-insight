from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from eduinsight_ai.api.deps import SourceServiceDep
from eduinsight_ai.domain.models import SourceModel

router = APIRouter(prefix="/sources", tags=["sources"])


class CreateSourceBody(BaseModel):
    type: str = Field(description="Connector type, e.g. wechat_rsshub")
    name: str
    config: dict[str, object] = Field(default_factory=dict)


class UpdateSourceBody(BaseModel):
    enabled: bool | None = None
    config: dict[str, object] | None = None


@router.post("", response_model=SourceModel)
def create_source(body: CreateSourceBody, service: SourceServiceDep) -> SourceModel:
    return service.create(source_type=body.type, name=body.name, config=body.config)


@router.get("", response_model=list[SourceModel])
def list_sources(service: SourceServiceDep) -> list[SourceModel]:
    return service.list()


@router.patch("/{source_id}", response_model=SourceModel)
def update_source(source_id: UUID, body: UpdateSourceBody, service: SourceServiceDep) -> SourceModel:
    source = service.update(source_id=source_id, enabled=body.enabled, config=body.config)
    if source is None:
        raise HTTPException(status_code=404, detail="Source not found")
    return source

