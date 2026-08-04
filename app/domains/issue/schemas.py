from datetime import datetime

from pydantic import BaseModel


class IssueResponse(BaseModel):
    number: int
    title: str
    state: str
    author_login: str | None
    comments: int
    created_at: datetime
    closed_at: datetime | None

    model_config = {"from_attributes": True}


class IssuesResponse(BaseModel):
    issues: list[IssueResponse]
    total_open: int
    total_closed: int
    avg_resolution_time_hours: float | None
