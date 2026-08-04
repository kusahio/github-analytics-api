from datetime import datetime

from pydantic import BaseModel


class ReleaseResponse(BaseModel):
    tag_name: str
    name: str | None
    prerelease: bool
    published_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ReleasesResponse(BaseModel):
    releases: list[ReleaseResponse]
    total_releases: int
    avg_days_between_releases: float | None
