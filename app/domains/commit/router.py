from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.domains.commit.repository import CommitRepository
from app.domains.commit.schemas import ActivityResponse
from app.domains.commit.service import CommitService
from app.domains.repository.repository import RepositoryRepository

router = APIRouter()


@router.get("/{owner}/{repository}/activity", response_model=ActivityResponse)
async def get_activity(
    owner: str,
    repository: str,
    db: AsyncSession = Depends(get_db),
) -> ActivityResponse:
    repo_repo = RepositoryRepository(db)
    full_name = f"{owner}/{repository}"
    repo = await repo_repo.get_by_full_name(full_name)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    commit_repo = CommitRepository(db)
    commits = await commit_repo.get_by_repository(repo.id)

    service = CommitService()
    activity = service.compute_activity(commits)

    return ActivityResponse(**activity)
