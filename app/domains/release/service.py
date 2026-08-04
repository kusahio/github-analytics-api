from __future__ import annotations

import numpy as np

from app.models import Release


class ReleaseService:
    def compute_releases(self, releases: list[Release]) -> dict:
        if not releases:
            return {
                "releases": [],
                "total_releases": 0,
                "avg_days_between_releases": None,
            }

        published = [r for r in releases if r.published_at]
        avg_days = None
        if len(published) > 1:
            dates = sorted([r.published_at for r in published], reverse=True)
            deltas = [(dates[i] - dates[i + 1]).days for i in range(len(dates) - 1)]
            avg_days = float(np.mean(deltas))

        releases_list = []
        for r in releases:
            releases_list.append({
                "tag_name": r.tag_name,
                "name": r.name,
                "prerelease": r.prerelease,
                "published_at": r.published_at,
                "created_at": r.created_at,
            })

        return {
            "releases": releases_list,
            "total_releases": len(releases),
            "avg_days_between_releases": round(avg_days, 1) if avg_days else None,
        }
