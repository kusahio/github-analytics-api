from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.domains.contributor.repository import ContributorRepository
from app.domains.contributor.schemas import ContributorsResponse
from app.domains.contributor.service import ContributorService
from app.domains.repository.repository import RepositoryRepository

router = APIRouter()


@router.get("/{owner}/{repository}/contributors", response_model=ContributorsResponse)
async def get_contributors(
    owner: str,
    repository: str,
    db: AsyncSession = Depends(get_db),
) -> ContributorsResponse:
    repo_repo = RepositoryRepository(db)
    full_name = f"{owner}/{repository}"
    repo = await repo_repo.get_by_full_name(full_name)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    contrib_repo = ContributorRepository(db)
    contributors = await contrib_repo.get_by_repository(repo.id)

    service = ContributorService()
    result = service.compute_contributors(contributors)

    return ContributorsResponse(**result)
