from datetime import datetime

from pydantic import BaseModel


class PullRequestResponse(BaseModel):
    number: int
    title: str
    state: str
    author_login: str | None
    merged: bool
    additions: int
    deletions: int
    comments: int
    created_at: datetime
    merged_at: datetime | None

    model_config = {"from_attributes": True}


class PullRequestsResponse(BaseModel):
    pull_requests: list[PullRequestResponse]
    total_open: int
    total_closed: int
    total_merged: int
    avg_merge_time_hours: float | None
