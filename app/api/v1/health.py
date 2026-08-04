from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.domains.commit.repository import CommitRepository
from app.domains.contributor.repository import ContributorRepository
from app.domains.issue.repository import IssueRepository
from app.domains.language.repository import LanguageRepository
from app.domains.pull_request.repository import PullRequestRepository
from app.domains.release.repository import ReleaseRepository
from app.domains.repository.repository import RepositoryRepository
from app.health_score import HealthScoreCalculator

router = APIRouter()


@router.get("/{owner}/{repository}/health")
async def get_health_score(
    owner: str,
    repository: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    repo_repo = RepositoryRepository(db)
    full_name = f"{owner}/{repository}"
    repo = await repo_repo.get_by_full_name(full_name)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")

    commits = await CommitRepository(db).get_by_repository(repo.id)
    contributors = await ContributorRepository(db).get_by_repository(repo.id)
    issues = await IssueRepository(db).get_by_repository(repo.id)
    prs = await PullRequestRepository(db).get_by_repository(repo.id)
    releases = await ReleaseRepository(db).get_by_repository(repo.id)
    languages = await LanguageRepository(db).get_by_repository(repo.id)

    calculator = HealthScoreCalculator()
    result = calculator.compute(
        repository=repo,
        commits=commits,
        contributors=contributors,
        issues=issues,
        pull_requests=prs,
        releases=releases,
        languages=languages,
    )

    return result
