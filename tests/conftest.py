from datetime import datetime, timedelta, timezone

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.health_score.calculator import HealthScoreCalculator
from app.health_score.factors import (
    CommitFrequencyFactor,
    CommunityEngagementFactor,
    ContributorDiversityFactor,
    IssueResolutionFactor,
    RecentActivityFactor,
    ReleaseFrequencyFactor,
)
from app.main import app
from app.models.base import (
    Commit,
    Contributor,
    Issue,
    Language,
    PullRequest,
    Release,
    Repository,
)


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def sample_repository():
    return Repository(
        id=1,
        github_id=12345,
        owner="test-owner",
        name="test-repo",
        full_name="test-owner/test-repo",
        description="Test repository",
        default_branch="main",
        stars=150,
        forks=30,
        open_issues=5,
        watchers=10,
        language="Python",
        created_at=datetime(2024, 1, 1, tzinfo=timezone.utc),
        updated_at=datetime(2024, 6, 1, tzinfo=timezone.utc),
        pushed_at=datetime(2024, 6, 15, tzinfo=timezone.utc),
    )


@pytest.fixture
def sample_commits():
    base_date = datetime(2024, 6, 1, tzinfo=timezone.utc)
    return [
        Commit(
            id=i,
            github_id=f"sha{i}",
            repository_id=1,
            sha=f"sha{i}",
            message=f"Commit {i}",
            author_name="Author",
            author_email="author@test.com",
            author_date=base_date - timedelta(days=i),
            committer_name="Committer",
            committer_email="committer@test.com",
            committer_date=base_date - timedelta(days=i),
            url=f"https://github.com/test/commit/{i}",
        )
        for i in range(20)
    ]


@pytest.fixture
def sample_contributors():
    return [
        Contributor(id=1, github_id=1, repository_id=1, login="user1", contributions=100),
        Contributor(id=2, github_id=2, repository_id=1, login="user2", contributions=50),
        Contributor(id=3, github_id=3, repository_id=1, login="user3", contributions=25),
    ]


@pytest.fixture
def sample_issues():
    base_date = datetime(2024, 6, 1, tzinfo=timezone.utc)
    return [
        Issue(
            id=1, github_id=1, repository_id=1, number=1, title="Issue 1",
            state="closed", author_login="user1", comments=3,
            created_at=base_date - timedelta(days=10),
            closed_at=base_date - timedelta(days=5),
            url="https://github.com/test/issue/1",
        ),
        Issue(
            id=2, github_id=2, repository_id=1, number=2, title="Issue 2",
            state="open", author_login="user2", comments=1,
            created_at=base_date - timedelta(days=2),
            url="https://github.com/test/issue/2",
        ),
    ]


@pytest.fixture
def sample_pull_requests():
    base_date = datetime(2024, 6, 1, tzinfo=timezone.utc)
    return [
        PullRequest(
            id=1, github_id=1, repository_id=1, number=1, title="PR 1",
            state="closed", author_login="user1", merged=True,
            merged_at=base_date - timedelta(days=3),
            additions=100, deletions=20, changed_files=5, comments=2,
            created_at=base_date - timedelta(days=7),
            url="https://github.com/test/pull/1",
        ),
        PullRequest(
            id=2, github_id=2, repository_id=1, number=2, title="PR 2",
            state="open", author_login="user2", merged=False,
            additions=50, deletions=10, changed_files=3, comments=0,
            created_at=base_date - timedelta(days=1),
            url="https://github.com/test/pull/2",
        ),
    ]


@pytest.fixture
def sample_releases():
    base_date = datetime(2024, 6, 1, tzinfo=timezone.utc)
    return [
        Release(
            id=1, github_id=1, repository_id=1, tag_name="v1.0.0",
            name="Release 1.0.0", author_login="user1", prerelease=False,
            draft=False, published_at=base_date - timedelta(days=30),
            created_at=base_date - timedelta(days=35),
            url="https://github.com/test/releases/1",
        ),
        Release(
            id=2, github_id=2, repository_id=1, tag_name="v1.1.0",
            name="Release 1.1.0", author_login="user1", prerelease=False,
            draft=False, published_at=base_date,
            created_at=base_date - timedelta(days=5),
            url="https://github.com/test/releases/2",
        ),
    ]


@pytest.fixture
def sample_languages():
    return [
        Language(id=1, repository_id=1, name="Python", bytes=50000, percentage=60.0),
        Language(id=2, repository_id=1, name="JavaScript", bytes=25000, percentage=30.0),
        Language(id=3, repository_id=1, name="HTML", bytes=8333, percentage=10.0),
    ]
