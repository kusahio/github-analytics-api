from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.domains.pull_request.repository import PullRequestRepository
from app.domains.pull_request.schemas import PullRequestsResponse
from app.domains.pull_request.service import PullRequestService
from app.domains.repository.repository import RepositoryRepository

router = APIRouter()


@router.get("/{owner}/{repository}/pull-requests", response_model=PullRequestsResponse)
async def get_pull_requests(
    owner: str,
    repository: str,
    db: AsyncSession = Depends(get_db),
) -> PullRequestsResponse:
    repo_repo = RepositoryRepository(db)
    full_name = f"{owner}/{repository}"
    repo = await repo_repo.get_by_full_name(full_name)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    pr_repo = PullRequestRepository(db)
    prs = await pr_repo.get_by_repository(repo.id)

    service = PullRequestService()
    result = service.compute_pull_requests(prs)

    return PullRequestsResponse(**result)
