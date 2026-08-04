import numpy as np

from app.health_score.factors.base import HealthFactor


class IssueResolutionFactor(HealthFactor):
    def name(self) -> str:
        return "issue_resolution"

    def weight(self) -> float:
        return 0.15

    def compute(self, context: dict) -> float:
        issues = context.get("issues", [])
        if not issues:
            return 0.0

        closed = [i for i in issues if i.state == "closed" and i.closed_at and i.created_at]
        if not closed:
            return 0.0

        resolution_times = [(i.closed_at - i.created_at).total_seconds() / 3600 for i in closed]
        avg_hours = float(np.mean(resolution_times))

        if avg_hours <= 24:
            return 1.0
        elif avg_hours <= 72:
            return 0.8
        elif avg_hours <= 168:
            return 0.5
        return 0.2
