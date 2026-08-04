from pydantic import BaseModel


class ContributorResponse(BaseModel):
    login: str
    contributions: int
    percentage: float
    avatar_url: str | None

    model_config = {"from_attributes": True}


class ContributorsResponse(BaseModel):
    contributors: list[ContributorResponse]
    total_contributors: int
    total_contributions: int
