from datetime import datetime

from pydantic import BaseModel


class RepositoryResponse(BaseModel):
    owner: str
    name: str
    full_name: str
    description: str | None
    default_branch: str
    stars: int
    forks: int
    open_issues: int
    watchers: int
    language: str | None
    created_at: datetime
    updated_at: datetime
    pushed_at: datetime | None

    model_config = {"from_attributes": True}


class RepositoryListResponse(BaseModel):
    repositories: list[RepositoryResponse]
    total: int
