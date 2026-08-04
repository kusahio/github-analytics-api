from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.domains.language.repository import LanguageRepository
from app.domains.language.schemas import LanguagesResponse
from app.domains.language.service import LanguageService
from app.domains.repository.repository import RepositoryRepository

router = APIRouter()


@router.get("/{owner}/{repository}/languages", response_model=LanguagesResponse)
async def get_languages(
    owner: str,
    repository: str,
    db: AsyncSession = Depends(get_db),
) -> LanguagesResponse:
    repo_repo = RepositoryRepository(db)
    full_name = f"{owner}/{repository}"
    repo = await repo_repo.get_by_full_name(full_name)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    lang_repo = LanguageRepository(db)
    languages = await lang_repo.get_by_repository(repo.id)

    service = LanguageService()
    result = service.compute_languages(languages)

    return LanguagesResponse(**result)
