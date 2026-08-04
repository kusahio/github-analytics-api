from app.health_score.factors.base import HealthFactor


class CommitFrequencyFactor(HealthFactor):
    def name(self) -> str:
        return "commit_frequency"

    def weight(self) -> float:
        return 0.20

    def compute(self, context: dict) -> float:
        commits = context.get("commits", [])
        if not commits:
            return 0.0

        dates = [c.author_date for c in commits if c.author_date]
        if not dates:
            return 0.0

        df_dates = sorted(dates)
        span_days = max((df_dates[-1] - df_dates[0]).days, 1)
        commits_per_day = len(commits) / span_days

        score = min(commits_per_day / 2.0, 1.0)
        return round(score, 2)
