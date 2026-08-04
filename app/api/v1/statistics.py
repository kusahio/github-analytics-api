from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_db
from app.domains.commit.repository import CommitRepository
from app.domains.commit.schemas import ActivityResponse
from app.domains.commit.service import CommitService
from app.domains.contributor.repository import ContributorRepository
from app.domains.contributor.schemas import ContributorResponse, ContributorsResponse
from app.domains.contributor.service import ContributorService
from app.domains.issue.repository import IssueRepository
from app.domains.issue.schemas import IssuesResponse
from app.domains.issue.service import IssueService
from app.domains.language.repository import LanguageRepository
from app.domains.language.schemas import LanguagesResponse
from app.domains.language.service import LanguageService
from app.domains.pull_request.repository import PullRequestRepository
from app.domains.pull_request.schemas import PullRequestsResponse
from app.domains.pull_request.service import PullRequestService
from app.domains.release.repository import ReleaseRepository
from app.domains.release.schemas import ReleasesResponse
from app.domains.release.service import ReleaseService
from app.domains.repository.repository import RepositoryRepository
from app.domains.repository.schemas import RepositoryResponse
from app.health_score import HealthScoreCalculator

router = APIRouter()


class StatisticsResponse:
    pass


@router.get("/{owner}/{repository}/statistics")
async def get_statistics(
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

    activity = CommitService().compute_activity(commits)
    contribs = ContributorService().compute_contributors(contributors)
    issues_data = IssueService().compute_issues(issues)
    prs_data = PullRequestService().compute_pull_requests(prs)
    releases_data = ReleaseService().compute_releases(releases)
    langs_data = LanguageService().compute_languages(languages)
    health = HealthScoreCalculator().compute(
        repository=repo,
        commits=commits,
        contributors=contributors,
        issues=issues,
        pull_requests=prs,
        releases=releases,
        languages=languages,
    )

    return {
        "repository": RepositoryResponse.model_validate(repo).model_dump(),
        "activity": activity,
        "contributors": contribs,
        "issues": issues_data,
        "pull_requests": prs_data,
        "releases": releases_data,
        "languages": langs_data,
        "health_score": health,
    }
