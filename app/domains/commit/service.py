from __future__ import annotations

import numpy as np
import pandas as pd

from app.models import Commit


class CommitService:
    def compute_activity(self, commits: list[Commit]) -> dict:
        if not commits:
            return {
                "commits_per_day": {},
                "commits_per_week": {},
                "commits_per_month": {},
                "total_commits": 0,
                "trend": "stable",
            }

        dates = [c.author_date for c in commits if c.author_date]
        if not dates:
            return {
                "commits_per_day": {},
                "commits_per_week": {},
                "commits_per_month": {},
                "total_commits": len(commits),
                "trend": "stable",
            }

        df = pd.DataFrame({"date": dates})
        df["date"] = pd.to_datetime(df["date"])

        commits_per_day = df.groupby(df["date"].dt.strftime("%Y-%m-%d")).size().to_dict()
        commits_per_week = df.groupby(df["date"].dt.strftime("%Y-W%W")).size().to_dict()
        commits_per_month = df.groupby(df["date"].dt.strftime("%Y-%m")).size().to_dict()

        trend = self._calculate_trend(commits_per_month)

        return {
            "commits_per_day": {str(k): int(v) for k, v in commits_per_day.items()},
            "commits_per_week": {str(k): int(v) for k, v in commits_per_week.items()},
            "commits_per_month": {str(k): int(v) for k, v in commits_per_month.items()},
            "total_commits": len(commits),
            "trend": trend,
        }

    def _calculate_trend(self, commits_per_month: dict[str, int]) -> str:
        if len(commits_per_month) < 2:
            return "stable"

        values = list(commits_per_month.values())
        recent = values[-3:] if len(values) >= 3 else values
        earlier = values[:-3] if len(values) >= 3 else values[:1]

        recent_avg = float(np.mean(recent))
        earlier_avg = float(np.mean(earlier)) if earlier else recent_avg

        if earlier_avg == 0:
            return "growing" if recent_avg > 0 else "stable"

        change = (recent_avg - earlier_avg) / earlier_avg
        if change > 0.1:
            return "growing"
        elif change < -0.1:
            return "declining"
        return "stable"
