from pydantic import BaseModel


class LanguageResponse(BaseModel):
    name: str
    bytes: int
    percentage: float

    model_config = {"from_attributes": True}


class LanguagesResponse(BaseModel):
    languages: list[LanguageResponse]
    total_bytes: int
