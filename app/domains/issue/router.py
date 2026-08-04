from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.domains.issue.repository import IssueRepository
from app.domains.issue.schemas import IssuesResponse
from app.domains.issue.service import IssueService
from app.domains.repository.repository import RepositoryRepository

router = APIRouter()


@router.get("/{owner}/{repository}/issues", response_model=IssuesResponse)
async def get_issues(
    owner: str,
    repository: str,
    db: AsyncSession = Depends(get_db),
) -> IssuesResponse:
    repo_repo = RepositoryRepository(db)
    full_name = f"{owner}/{repository}"
    repo = await repo_repo.get_by_full_name(full_name)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    issue_repo = IssueRepository(db)
    issues = await issue_repo.get_by_repository(repo.id)

    service = IssueService()
    result = service.compute_issues(issues)

    return IssuesResponse(**result)
