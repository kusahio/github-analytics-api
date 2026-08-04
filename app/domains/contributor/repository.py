from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Contributor


class ContributorRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def upsert_batch(self, repository_id: int, contributors: list[dict[str, Any]]) -> None:
        for contrib_data in contributors:
            github_id = contrib_data["github_id"]
            result = await self.db.execute(
                select(Contributor).where(
                    Contributor.github_id == github_id,
                    Contributor.repository_id == repository_id,
                )
            )
            existing = result.scalar_one_or_none()
            if existing:
                existing.contributions = contrib_data.get("contributions", existing.contributions)
                existing.login = contrib_data.get("login", existing.login)
                existing.avatar_url = contrib_data.get("avatar_url", existing.avatar_url)
            else:
                contributor = Contributor(repository_id=repository_id, **contrib_data)
                self.db.add(contributor)
        await self.db.flush()

    async def get_by_repository(self, repository_id: int) -> list[Contributor]:
        result = await self.db.execute(
            select(Contributor)
            .where(Contributor.repository_id == repository_id)
            .order_by(Contributor.contributions.desc())
        )
        return list(result.scalars().all())
