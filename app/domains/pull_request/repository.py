from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import PullRequest


class PullRequestRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def upsert_batch(self, repository_id: int, prs: list[dict[str, Any]]) -> None:
        for pr_data in prs:
            github_id = pr_data["github_id"]
            result = await self.db.execute(
                select(PullRequest).where(PullRequest.github_id == github_id)
            )
            existing = result.scalar_one_or_none()
            if existing:
                for key, value in pr_data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
            else:
                pr = PullRequest(repository_id=repository_id, **pr_data)
                self.db.add(pr)
        await self.db.flush()

    async def get_by_repository(self, repository_id: int) -> list[PullRequest]:
        result = await self.db.execute(
            select(PullRequest)
            .where(PullRequest.repository_id == repository_id)
            .order_by(PullRequest.created_at.desc())
        )
        return list(result.scalars().all())
