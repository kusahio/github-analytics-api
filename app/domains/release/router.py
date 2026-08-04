from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.domains.release.repository import ReleaseRepository
from app.domains.release.schemas import ReleasesResponse
from app.domains.release.service import ReleaseService
from app.domains.repository.repository import RepositoryRepository

router = APIRouter()


@router.get("/{owner}/{repository}/releases", response_model=ReleasesResponse)
async def get_releases(
    owner: str,
    repository: str,
    db: AsyncSession = Depends(get_db),
) -> ReleasesResponse:
    repo_repo = RepositoryRepository(db)
    full_name = f"{owner}/{repository}"
    repo = await repo_repo.get_by_full_name(full_name)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    release_repo = ReleaseRepository(db)
    releases = await release_repo.get_by_repository(repo.id)

    service = ReleaseService()
    result = service.compute_releases(releases)

    return ReleasesResponse(**result)
