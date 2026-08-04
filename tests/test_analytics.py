import pytest

from app.domains.commit.service import CommitService
from app.domains.contributor.service import ContributorService
from app.domains.issue.service import IssueService
from app.domains.language.service import LanguageService
from app.domains.pull_request.service import PullRequestService
from app.domains.release.service import ReleaseService
from app.health_score.calculator import HealthScoreCalculator
from app.health_score.factors import (
    CommitFrequencyFactor,
    CommunityEngagementFactor,
    ContributorDiversityFactor,
    IssueResolutionFactor,
    RecentActivityFactor,
    ReleaseFrequencyFactor,
)


class TestCommitService:
    def test_compute_activity_empty(self):
        service = CommitService()
        result = service.compute_activity([])
        assert result["total_commits"] == 0
        assert result["trend"] == "stable"

    def test_compute_activity_with_commits(self, sample_commits):
        service = CommitService()
        result = service.compute_activity(sample_commits)
        assert result["total_commits"] == 20
        assert len(result["commits_per_day"]) > 0


class TestContributorService:
    def test_compute_contributors_empty(self):
        service = ContributorService()
        result = service.compute_contributors([])
        assert result["total_contributors"] == 0

    def test_compute_contributors_with_data(self, sample_contributors):
        service = ContributorService()
        result = service.compute_contributors(sample_contributors)
        assert result["total_contributors"] == 3
        assert result["total_contributions"] == 175
        assert result["contributors"][0]["percentage"] > 50


class TestIssueService:
    def test_compute_issues_empty(self):
        service = IssueService()
        result = service.compute_issues([])
        assert result["total_open"] == 0

    def test_compute_issues_with_data(self, sample_issues):
        service = IssueService()
        result = service.compute_issues(sample_issues)
        assert result["total_open"] == 1
        assert result["total_closed"] == 1
        assert result["avg_resolution_time_hours"] == 120.0


class TestPullRequestService:
    def test_compute_pull_requests_empty(self):
        service = PullRequestService()
        result = service.compute_pull_requests([])
        assert result["total_open"] == 0

    def test_compute_pull_requests_with_data(self, sample_pull_requests):
        service = PullRequestService()
        result = service.compute_pull_requests(sample_pull_requests)
        assert result["total_open"] == 1
        assert result["total_merged"] == 1
        assert result["avg_merge_time_hours"] == 96.0


class TestReleaseService:
    def test_compute_releases_empty(self):
        service = ReleaseService()
        result = service.compute_releases([])
        assert result["total_releases"] == 0

    def test_compute_releases_with_data(self, sample_releases):
        service = ReleaseService()
        result = service.compute_releases(sample_releases)
        assert result["total_releases"] == 2
        assert result["avg_days_between_releases"] == 30.0


class TestLanguageService:
    def test_compute_languages_empty(self):
        service = LanguageService()
        result = service.compute_languages([])
        assert result["total_bytes"] == 0

    def test_compute_languages_with_data(self, sample_languages):
        service = LanguageService()
        result = service.compute_languages(sample_languages)
        assert result["total_bytes"] == 83333
        assert len(result["languages"]) == 3


class TestHealthScoreFactors:
    def test_commit_frequency_no_commits(self):
        factor = CommitFrequencyFactor()
        assert factor.compute({"commits": []}) == 0.0

    def test_commit_frequency_with_commits(self, sample_commits):
        factor = CommitFrequencyFactor()
        score = factor.compute({"commits": sample_commits})
        assert 0.0 <= score <= 1.0

    def test_recent_activity_no_commits(self):
        factor = RecentActivityFactor()
        assert factor.compute({"commits": []}) == 0.0

    def test_contributor_diversity_empty(self):
        factor = ContributorDiversityFactor()
        assert factor.compute({"contributors": []}) == 0.0

    def test_contributor_diversity(self, sample_contributors):
        factor = ContributorDiversityFactor()
        score = factor.compute({"contributors": sample_contributors})
        assert score == 0.3

    def test_release_frequency_empty(self):
        factor = ReleaseFrequencyFactor()
        assert factor.compute({"releases": []}) == 0.0

    def test_release_frequency(self, sample_releases):
        factor = ReleaseFrequencyFactor()
        score = factor.compute({"releases": sample_releases})
        assert 0.0 <= score <= 1.0

    def test_issue_resolution_empty(self):
        factor = IssueResolutionFactor()
        assert factor.compute({"issues": []}) == 0.0

    def test_issue_resolution(self, sample_issues):
        factor = IssueResolutionFactor()
        score = factor.compute({"issues": sample_issues})
        assert 0.0 <= score <= 1.0

    def test_community_engagement(self, sample_repository):
        factor = CommunityEngagementFactor()
        score = factor.compute({"repository": sample_repository})
        assert 0.0 <= score <= 1.0


class TestHealthScoreCalculator:
    def test_calculator_default_factors(self):
        calc = HealthScoreCalculator()
        assert len(calc._factors) == 6

    def test_register_custom_factor(self):
        from app.health_score.factors.base import HealthFactor

        class CustomFactor(HealthFactor):
            def name(self):
                return "custom"

            def weight(self):
                return 0.5

            def compute(self, context):
                return 0.8

        calc = HealthScoreCalculator()
        calc.register_factor(CustomFactor())
        assert len(calc._factors) == 7

    def test_calculator_no_duplicate_factors(self):
        calc = HealthScoreCalculator()

        class SameNameFactor:
            def name(self):
                return "commit_frequency"

        calc.register_factor(SameNameFactor())
        assert len(calc._factors) == 6

    def test_compute_score(
        self, sample_repository, sample_commits, sample_contributors,
        sample_issues, sample_pull_requests, sample_releases, sample_languages,
    ):
        calc = HealthScoreCalculator()
        result = calc.compute(
            repository=sample_repository,
            commits=sample_commits,
            contributors=sample_contributors,
            issues=sample_issues,
            pull_requests=sample_pull_requests,
            releases=sample_releases,
            languages=sample_languages,
        )
        assert 0 <= result["score"] <= 100
        assert len(result["factors"]) == 6
        assert isinstance(result["recommendation"], str)
