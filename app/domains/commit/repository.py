from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Commit


class CommitRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def upsert_batch(self, repository_id: int, commits: list[dict[str, Any]]) -> None:
        for commit_data in commits:
            github_id = commit_data["github_id"]
            result = await self.db.execute(
                select(Commit).where(Commit.github_id == github_id)
            )
            existing = result.scalar_one_or_none()
            if not existing:
                commit = Commit(repository_id=repository_id, **commit_data)
                self.db.add(commit)
        await self.db.flush()

    async def get_by_repository(self, repository_id: int) -> list[Commit]:
        result = await self.db.execute(
            select(Commit)
            .where(Commit.repository_id == repository_id)
            .order_by(Commit.author_date.desc())
        )
        return list(result.scalars().all())
