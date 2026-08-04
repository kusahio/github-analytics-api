from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Repository


class RepositoryRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_full_name(self, full_name: str) -> Repository | None:
        result = await self.db.execute(
            select(Repository).where(Repository.full_name == full_name)
        )
        return result.scalar_one_or_none()

    async def get_by_full_name_with_relations(self, full_name: str) -> Repository | None:
        result = await self.db.execute(
            select(Repository)
            .options(
                selectinload(Repository.commits),
                selectinload(Repository.contributors),
                selectinload(Repository.issues),
                selectinload(Repository.pull_requests),
                selectinload(Repository.releases),
                selectinload(Repository.languages),
            )
            .where(Repository.full_name == full_name)
        )
        return result.scalar_one_or_none()

    async def list_all(self) -> list[Repository]:
        result = await self.db.execute(select(Repository))
        return list(result.scalars().all())

    async def upsert(self, data: dict[str, Any]) -> Repository:
        full_name = data["full_name"]
        existing = await self.get_by_full_name(full_name)

        if existing:
            for key, value in data.items():
                if hasattr(existing, key):
                    setattr(existing, key, value)
            await self.db.flush()
            return existing

        repo = Repository(**data)
        self.db.add(repo)
        await self.db.flush()
        return repo
