from __future__ import annotations

import numpy as np

from app.models import PullRequest


class PullRequestService:
    def compute_pull_requests(self, prs: list[PullRequest]) -> dict:
        if not prs:
            return {
                "pull_requests": [],
                "total_open": 0,
                "total_closed": 0,
                "total_merged": 0,
                "avg_merge_time_hours": None,
            }

        open_prs = [p for p in prs if p.state == "open"]
        closed_prs = [p for p in prs if p.state == "closed"]
        merged_prs = [p for p in prs if p.merged]

        merge_times = []
        for p in merged_prs:
            if p.merged_at and p.created_at:
                delta = p.merged_at - p.created_at
                merge_times.append(delta.total_seconds() / 3600)

        avg_merge = float(np.mean(merge_times)) if merge_times else None

        prs_list = []
        for p in prs:
            prs_list.append({
                "number": p.number,
                "title": p.title,
                "state": p.state,
                "author_login": p.author_login,
                "merged": p.merged,
                "additions": p.additions,
                "deletions": p.deletions,
                "comments": p.comments,
                "created_at": p.created_at,
                "merged_at": p.merged_at,
            })

        return {
            "pull_requests": prs_list,
            "total_open": len(open_prs),
            "total_closed": len(closed_prs),
            "total_merged": len(merged_prs),
            "avg_merge_time_hours": round(avg_merge, 2) if avg_merge else None,
        }
