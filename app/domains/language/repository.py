from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Language


class LanguageRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def upsert_batch(self, repository_id: int, languages: list[dict[str, Any]]) -> None:
        for lang_data in languages:
            result = await self.db.execute(
                select(Language).where(
                    Language.repository_id == repository_id,
                    Language.name == lang_data["name"],
                )
            )
            existing = result.scalar_one_or_none()
            if existing:
                existing.bytes = lang_data.get("bytes", existing.bytes)
                existing.percentage = lang_data.get("percentage", existing.percentage)
            else:
                lang = Language(repository_id=repository_id, **lang_data)
                self.db.add(lang)
        await self.db.flush()

    async def get_by_repository(self, repository_id: int) -> list[Language]:
        result = await self.db.execute(
            select(Language)
            .where(Language.repository_id == repository_id)
            .order_by(Language.percentage.desc())
        )
        return list(result.scalars().all())
