from pydantic import BaseModel


class ActivityResponse(BaseModel):
    commits_per_day: dict[str, int]
    commits_per_week: dict[str, int]
    commits_per_month: dict[str, int]
    total_commits: int
    trend: str
