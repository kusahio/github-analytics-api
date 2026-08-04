from app.health_score.factors.base import HealthFactor


class CommunityEngagementFactor(HealthFactor):
    def name(self) -> str:
        return "community_engagement"

    def weight(self) -> float:
        return 0.15

    def compute(self, context: dict) -> float:
        repo = context.get("repository")
        if not repo:
            return 0.0

        stars = repo.stars
        forks = repo.forks

        star_score = min(stars / 1000.0, 1.0)
        fork_score = min(forks / 100.0, 1.0)

        score = (star_score * 0.6) + (fork_score * 0.4)
        return round(score, 2)
