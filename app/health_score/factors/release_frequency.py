import numpy as np

from app.health_score.factors.base import HealthFactor


class ReleaseFrequencyFactor(HealthFactor):
    def name(self) -> str:
        return "release_frequency"

    def weight(self) -> float:
        return 0.15

    def compute(self, context: dict) -> float:
        releases = context.get("releases", [])
        if not releases:
            return 0.0

        published = [r.published_at for r in releases if r.published_at]
        if len(published) < 2:
            return 0.3

        dates = sorted(published, reverse=True)
        avg_days = np.mean([(dates[i] - dates[i + 1]).days for i in range(len(dates) - 1)])

        if avg_days <= 30:
            return 1.0
        elif avg_days <= 90:
            return 0.7
        elif avg_days <= 180:
            return 0.4
        return 0.2
