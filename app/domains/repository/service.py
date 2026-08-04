from __future__ import annotations

import logging
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.github.client import GitHubClient, GitHubClientError
from app.domains.commit.repository import CommitRepository
from app.domains.contributor.repository import ContributorRepository
from app.domains.issue.repository import IssueRepository
from app.domains.language.repository import LanguageRepository
from app.domains.pull_request.repository import PullRequestRepository
from app.domains.release.repository import ReleaseRepository
from app.domains.repository.repository import RepositoryRepository
from app.models import Repository

logger = logging.getLogger(__name__)


class RepositoryService:
    def __init__(self, db: AsyncSession, github_client: GitHubClient) -> None:
        self.db = db
        self.github_client = github_client
        self.repo_repo = RepositoryRepository(db)
        self.commit_repo = CommitRepository(db)
        self.contributor_repo = ContributorRepository(db)
        self.issue_repo = IssueRepository(db)
        self.pr_repo = PullRequestRepository(db)
        self.release_repo = ReleaseRepository(db)
        self.language_repo = LanguageRepository(db)

    def _parse_datetime(self, value: str | None) -> datetime | None:
        if value:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        return None

    async def sync_repository(self, owner: str, repo_name: str) -> Repository:
        logger.info("Syncing repository %s/%s", owner, repo_name)

        try:
            repo_data = await self.github_client.get_repo(owner, repo_name)
        except GitHubClientError as e:
            logger.error("Failed to fetch repo %s/%s: %s", owner, repo_name, e)
            raise

        repository = await self.repo_repo.upsert({
            "github_id": repo_data["id"],
            "owner": owner,
            "name": repo_name,
            "full_name": f"{owner}/{repo_name}",
            "description": repo_data.get("description"),
            "default_branch": repo_data.get("default_branch", "main"),
            "stars": repo_data.get("stargazers_count", 0),
            "forks": repo_data.get("forks_count", 0),
            "open_issues": repo_data.get("open_issues_count", 0),
            "watchers": repo_data.get("watchers_count", 0),
            "language": repo_data.get("language"),
            "created_at": self._parse_datetime(repo_data.get("created_at")) or datetime.now(),
            "updated_at": self._parse_datetime(repo_data.get("updated_at")) or datetime.now(),
            "pushed_at": self._parse_datetime(repo_data.get("pushed_at")),
        })

        await self.db.commit()
        logger.info("Repository %s/%s synced successfully", owner, repo_name)
        return repository

    async def sync_commits(self, repository_id: int, owner: str, repo_name: str) -> None:
        logger.info("Syncing commits for %s/%s", owner, repo_name)
        commits_data = await self.github_client.get_commits(owner, repo_name)

        commits = []
        for c in commits_data:
            commit_info = c.get("commit", {})
            author = commit_info.get("author", {})
            committer = commit_info.get("committer", {})
            commits.append({
                "github_id": c["sha"],
                "sha": c["sha"],
                "message": commit_info.get("message"),
                "author_name": author.get("name"),
                "author_email": author.get("email"),
                "author_date": self._parse_datetime(author.get("date")),
                "committer_name": committer.get("name"),
                "committer_email": committer.get("email"),
                "committer_date": self._parse_datetime(committer.get("date")),
                "url": c.get("html_url", ""),
            })

        await self.commit_repo.upsert_batch(repository_id, commits)
        await self.db.commit()

    async def sync_contributors(self, repository_id: int, owner: str, repo_name: str) -> None:
        logger.info("Syncing contributors for %s/%s", owner, repo_name)
        contribs_data = await self.github_client.get_contributors(owner, repo_name)

        contributors = []
        for c in contribs_data:
            contributors.append({
                "github_id": c["id"],
                "login": c["login"],
                "avatar_url": c.get("avatar_url"),
                "contributions": c.get("contributions", 0),
            })

        await self.contributor_repo.upsert_batch(repository_id, contributors)
        await self.db.commit()

    async def sync_issues(self, repository_id: int, owner: str, repo_name: str) -> None:
        logger.info("Syncing issues for %s/%s", owner, repo_name)
        issues_data = await self.github_client.get_issues(owner, repo_name)

        issues = []
        for i in issues_data:
            if "pull_request" in i:
                continue
            issues.append({
                "github_id": i["id"],
                "number": i["number"],
                "title": i["title"],
                "state": i["state"],
                "author_login": i.get("user", {}).get("login"),
                "labels": str([l["name"] for l in i.get("labels", [])]),
                "assignee_login": (i.get("assignee") or {}).get("login"),
                "comments": i.get("comments", 0),
                "created_at": self._parse_datetime(i.get("created_at")) or datetime.now(),
                "updated_at": self._parse_datetime(i.get("updated_at")),
                "closed_at": self._parse_datetime(i.get("closed_at")),
                "url": i.get("html_url", ""),
            })

        await self.issue_repo.upsert_batch(repository_id, issues)
        await self.db.commit()

    async def sync_pull_requests(self, repository_id: int, owner: str, repo_name: str) -> None:
        logger.info("Syncing pull requests for %s/%s", owner, repo_name)
        prs_data = await self.github_client.get_pull_requests(owner, repo_name)

        prs = []
        for pr in prs_data:
            prs.append({
                "github_id": pr["id"],
                "number": pr["number"],
                "title": pr["title"],
                "state": pr["state"],
                "author_login": pr.get("user", {}).get("login"),
                "merged": pr.get("merged", False),
                "merged_at": self._parse_datetime(pr.get("merged_at")),
                "merged_by": pr.get("merged_by", {}).get("login") if pr.get("merged_by") else None,
                "additions": pr.get("additions", 0),
                "deletions": pr.get("deletions", 0),
                "changed_files": pr.get("changed_files", 0),
                "comments": pr.get("comments", 0),
                "review_comments": pr.get("review_comments", 0),
                "created_at": self._parse_datetime(pr.get("created_at")) or datetime.now(),
                "updated_at": self._parse_datetime(pr.get("updated_at")),
                "closed_at": self._parse_datetime(pr.get("closed_at")),
                "url": pr.get("html_url", ""),
            })

        await self.pr_repo.upsert_batch(repository_id, prs)
        await self.db.commit()

    async def sync_releases(self, repository_id: int, owner: str, repo_name: str) -> None:
        logger.info("Syncing releases for %s/%s", owner, repo_name)
        releases_data = await self.github_client.get_releases(owner, repo_name)

        releases = []
        for r in releases_data:
            releases.append({
                "github_id": r["id"],
                "tag_name": r["tag_name"],
                "name": r.get("name"),
                "author_login": r.get("author", {}).get("login"),
                "prerelease": r.get("prerelease", False),
                "draft": r.get("draft", False),
                "body": r.get("body"),
                "tarball_url": r.get("tarball_url"),
                "zipball_url": r.get("zipball_url"),
                "published_at": self._parse_datetime(r.get("published_at")),
                "created_at": self._parse_datetime(r.get("created_at")) or datetime.now(),
                "url": r.get("html_url", ""),
            })

        await self.release_repo.upsert_batch(repository_id, releases)
        await self.db.commit()

    async def sync_languages(self, repository_id: int, owner: str, repo_name: str) -> None:
        logger.info("Syncing languages for %s/%s", owner, repo_name)
        lang_data = await self.github_client.get_languages(owner, repo_name)

        total_bytes = sum(lang_data.values()) if lang_data else 1
        languages = []
        for name, byte_count in lang_data.items():
            languages.append({
                "name": name,
                "bytes": byte_count,
                "percentage": round((byte_count / total_bytes) * 100, 2),
            })

        await self.language_repo.upsert_batch(repository_id, languages)
        await self.db.commit()

    async def sync_full(self, owner: str, repo_name: str) -> Repository:
        repository = await self.sync_repository(owner, repo_name)
        repo_id = repository.id

        await self.sync_commits(repo_id, owner, repo_name)
        await self.sync_contributors(repo_id, owner, repo_name)
        await self.sync_issues(repo_id, owner, repo_name)
        await self.sync_pull_requests(repo_id, owner, repo_name)
        await self.sync_releases(repo_id, owner, repo_name)
        await self.sync_languages(repo_id, owner, repo_name)

        return repository
