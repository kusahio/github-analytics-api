from __future__ import annotations

from app.models import Language


class LanguageService:
    def compute_languages(self, languages: list[Language]) -> dict:
        if not languages:
            return {
                "languages": [],
                "total_bytes": 0,
            }

        total_bytes = sum(l.bytes for l in languages)
        langs_list = []
        for l in languages:
            langs_list.append({
                "name": l.name,
                "bytes": l.bytes,
                "percentage": l.percentage,
            })

        return {
            "languages": langs_list,
            "total_bytes": total_bytes,
        }
