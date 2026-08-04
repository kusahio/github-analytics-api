from datetime import datetime

from app.health_score.factors.base import HealthFactor


class RecentActivityFactor(HealthFactor):
    def name(self) -> str:
        return "recent_activity"

    def weight(self) -> float:
        return 0.20

    def compute(self, context: dict) -> float:
        commits = context.get("commits", [])
        if not commits:
            return 0.0

        dates = [c.author_date for c in commits if c.author_date]
        if not dates:
            return 0.0

        most_recent = max(dates)
        days_since = (datetime.now(most_recent.tzinfo) - most_recent).days

        if days_since <= 7:
            return 1.0
        elif days_since <= 30:
            return 0.8
        elif days_since <= 90:
            return 0.5
        elif days_since <= 180:
            return 0.3
        return 0.1
