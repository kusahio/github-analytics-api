from app.health_score.factors.base import HealthFactor


class ContributorDiversityFactor(HealthFactor):
    def name(self) -> str:
        return "contributor_diversity"

    def weight(self) -> float:
        return 0.15

    def compute(self, context: dict) -> float:
        contributors = context.get("contributors", [])
        if not contributors:
            return 0.0

        total = len(contributors)
        score = min(total / 10.0, 1.0)
        return round(score, 2)
