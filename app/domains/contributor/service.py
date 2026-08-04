from __future__ import annotations

from app.models import Contributor


class ContributorService:
    def compute_contributors(self, contributors: list[Contributor]) -> dict:
        if not contributors:
            return {
                "contributors": [],
                "total_contributors": 0,
                "total_contributions": 0,
            }

        total_contributions = sum(c.contributions for c in contributors)
        result = []
        for c in contributors:
            percentage = (c.contributions / total_contributions * 100) if total_contributions > 0 else 0.0
            result.append({
                "login": c.login,
                "contributions": c.contributions,
                "percentage": round(percentage, 2),
                "avatar_url": c.avatar_url,
            })

        return {
            "contributors": result,
            "total_contributors": len(contributors),
            "total_contributions": total_contributions,
        }
