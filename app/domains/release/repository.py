from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Release


class ReleaseRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def upsert_batch(self, repository_id: int, releases: list[dict[str, Any]]) -> None:
        for release_data in releases:
            github_id = release_data["github_id"]
            result = await self.db.execute(
                select(Release).where(Release.github_id == github_id)
            )
            existing = result.scalar_one_or_none()
            if existing:
                for key, value in release_data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
            else:
                release = Release(repository_id=repository_id, **release_data)
                self.db.add(release)
        await self.db.flush()

    async def get_by_repository(self, repository_id: int) -> list[Release]:
        result = await self.db.execute(
            select(Release)
            .where(Release.repository_id == repository_id)
            .order_by(Release.published_at.desc())
        )
        return list(result.scalars().all())
