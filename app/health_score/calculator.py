from __future__ import annotations

from app.health_score.factors import (
    CommitFrequencyFactor,
    CommunityEngagementFactor,
    ContributorDiversityFactor,
    HealthFactor,
    IssueResolutionFactor,
    RecentActivityFactor,
    ReleaseFrequencyFactor,
)
from app.models import Commit, Contributor, Issue, Language, PullRequest, Release, Repository


class HealthScoreCalculator:
    def __init__(self) -> None:
        self._factors: list[HealthFactor] = []
        self._register_default_factors()

    def _register_default_factors(self) -> None:
        self._factors = [
            CommitFrequencyFactor(),
            RecentActivityFactor(),
            ContributorDiversityFactor(),
            ReleaseFrequencyFactor(),
            IssueResolutionFactor(),
            CommunityEngagementFactor(),
        ]

    def register_factor(self, factor: HealthFactor) -> None:
        existing = [f.name() for f in self._factors]
        if factor.name() not in existing:
            self._factors.append(factor)

    def compute(
        self,
        repository: Repository,
        commits: list[Commit],
        contributors: list[Contributor],
        issues: list[Issue],
        pull_requests: list[PullRequest],
        releases: list[Release],
        languages: list[Language],
    ) -> dict:
        context = {
            "repository": repository,
            "commits": commits,
            "contributors": contributors,
            "issues": issues,
            "pull_requests": pull_requests,
            "releases": releases,
            "languages": languages,
        }

        factors = {}
        weighted_sum = 0.0
        total_weight = 0.0

        for factor in self._factors:
            score = factor.compute(context)
            factors[factor.name()] = score
            weighted_sum += score * factor.weight()
            total_weight += factor.weight()

        final_score = (weighted_sum / total_weight * 100) if total_weight > 0 else 0.0
        final_score = round(min(final_score, 100.0), 1)

        recommendation = self._generate_recommendation(factors)

        return {
            "score": final_score,
            "factors": factors,
            "recommendation": recommendation,
        }

    def _generate_recommendation(self, factors: dict[str, float]) -> str:
        weakest = min(factors.items(), key=lambda x: x[1])
        recommendations = {
            "commit_frequency": "Increase commit frequency to show active development.",
            "recent_activity": "The repository needs more recent activity.",
            "contributor_diversity": "Encourage more contributors to join the project.",
            "release_frequency": "Release more frequently to provide regular updates.",
            "issue_resolution": "Improve issue resolution time for better maintenance.",
            "community_engagement": "Work on community engagement (stars, forks).",
        }
        return recommendations.get(weakest[0], "Keep up the good work!")
