from __future__ import annotations

from fastapi import APIRouter

from eduinsight_ai.api.deps import SettingsDep
from eduinsight_ai.shared.utils import utc_now

router = APIRouter(tags=["health"])


@router.get("/healthz")
def healthcheck(settings: SettingsDep) -> dict[str, object]:
    return {
        "status": "ok",
        "app": settings.app_name,
        "env": settings.app_env,
        "time": utc_now().isoformat(),
    }

