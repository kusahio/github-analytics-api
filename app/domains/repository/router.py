from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.infrastructure.github.client import GitHubClientError, github_client
from app.domains.repository.repository import RepositoryRepository
from app.domains.repository.schemas import RepositoryListResponse, RepositoryResponse
from app.domains.repository.service import RepositoryService

router = APIRouter()


@router.get("/", response_model=RepositoryListResponse)
async def list_repositories(db: AsyncSession = Depends(get_db)) -> RepositoryListResponse:
    repo_repo = RepositoryRepository(db)
    repos = await repo_repo.list_all()
    return RepositoryListResponse(
        repositories=[RepositoryResponse.model_validate(r) for r in repos],
        total=len(repos),
    )


@router.post("/{owner}/{repository}/sync")
async def sync_repository(
    owner: str,
    repository: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    try:
        service = RepositoryService(db, github_client)
        repo = await service.sync_full(owner, repository)
        return {"status": "ok", "repository": repo.full_name}
    except GitHubClientError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.get("/{owner}/{repository}", response_model=RepositoryResponse)
async def get_repository(
    owner: str,
    repository: str,
    db: AsyncSession = Depends(get_db),
) -> RepositoryResponse:
    repo_repo = RepositoryRepository(db)
    full_name = f"{owner}/{repository}"
    repo = await repo_repo.get_by_full_name(full_name)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    return RepositoryResponse.model_validate(repo)
