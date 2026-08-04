from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Issue


class IssueRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def upsert_batch(self, repository_id: int, issues: list[dict[str, Any]]) -> None:
        for issue_data in issues:
            github_id = issue_data["github_id"]
            result = await self.db.execute(
                select(Issue).where(Issue.github_id == github_id)
            )
            existing = result.scalar_one_or_none()
            if existing:
                for key, value in issue_data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
            else:
                issue = Issue(repository_id=repository_id, **issue_data)
                self.db.add(issue)
        await self.db.flush()

    async def get_by_repository(self, repository_id: int) -> list[Issue]:
        result = await self.db.execute(
            select(Issue)
            .where(Issue.repository_id == repository_id)
            .order_by(Issue.created_at.desc())
        )
        return list(result.scalars().all())
