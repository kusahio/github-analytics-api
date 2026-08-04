from __future__ import annotations

import numpy as np

from app.models import Issue


class IssueService:
    def compute_issues(self, issues: list[Issue]) -> dict:
        if not issues:
            return {
                "issues": [],
                "total_open": 0,
                "total_closed": 0,
                "avg_resolution_time_hours": None,
            }

        open_issues = [i for i in issues if i.state == "open"]
        closed_issues = [i for i in issues if i.state == "closed"]

        resolution_times = []
        for i in closed_issues:
            if i.closed_at and i.created_at:
                delta = i.closed_at - i.created_at
                resolution_times.append(delta.total_seconds() / 3600)

        avg_resolution = float(np.mean(resolution_times)) if resolution_times else None

        issues_list = []
        for i in issues:
            issues_list.append({
                "number": i.number,
                "title": i.title,
                "state": i.state,
                "author_login": i.author_login,
                "comments": i.comments,
                "created_at": i.created_at,
                "closed_at": i.closed_at,
            })

        return {
            "issues": issues_list,
            "total_open": len(open_issues),
            "total_closed": len(closed_issues),
            "avg_resolution_time_hours": round(avg_resolution, 2) if avg_resolution else None,
        }
