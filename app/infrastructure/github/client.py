from __future__ import annotations

import logging
from typing import Any

import httpx
from tenacity import (
    RetryError,
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.infrastructure.config import settings

logger = logging.getLogger(__name__)

RATE_LIMIT_RESET_BUFFER_SECONDS = 60


class GitHubClientError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"GitHub API error {status_code}: {message}")


class GitHubClient:
    def __init__(self, token: str | None = None) -> None:
        self.base_url = settings.GITHUB_API_BASE_URL
        headers: dict[str, str] = {
            "Accept": "application/vnd.github.v3+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if token:
            headers["Authorization"] = f"Bearer {token}"
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=headers,
            timeout=30.0,
        )

    async def close(self) -> None:
        await self.client.aclose()

    async def _handle_rate_limit(self, response: httpx.Response) -> None:
        if response.status_code == 403:
            remaining = response.headers.get("X-RateLimit-Remaining")
            if remaining == "0":
                reset_time = response.headers.get("X-RateLimit-Reset", "unknown")
                logger.warning("Rate limit reached. Resets at: %s", reset_time)
                raise GitHubClientError(403, f"Rate limit exceeded. Resets at {reset_time}")

    @retry(
        retry=retry_if_exception_type(httpx.TransportError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    async def _request(self, method: str, url: str, **kwargs: Any) -> httpx.Response:
        response = await self.client.request(method, url, **kwargs)
        await self._handle_rate_limit(response)
        if response.status_code >= 400:
            raise GitHubClientError(response.status_code, response.text)
        return response

    async def get(self, url: str, **kwargs: Any) -> Any:
        response = await self._request("GET", url, **kwargs)
        return response.json()

    async def get_paginated(self, url: str, params: dict[str, Any] | None = None) -> list[Any]:
        all_items: list[Any] = []
        page = 1
        per_page = 100

        while True:
            request_params = params or {}
            request_params["page"] = page
            request_params["per_page"] = per_page

            try:
                response = await self._request("GET", url, params=request_params)
                items = response.json()
            except RetryError:
                logger.error("Failed to fetch page %d after retries", page)
                break
            except GitHubClientError as e:
                logger.error("GitHub API error on page %d: %s", page, e)
                break

            if not items:
                break

            all_items.extend(items)

            if len(items) < per_page:
                break

            page += 1

        return all_items

    async def get_repo(self, owner: str, repo: str) -> Any:
        return await self.get(f"/repos/{owner}/{repo}")

    async def get_commits(self, owner: str, repo: str) -> list[Any]:
        return await self.get_paginated(f"/repos/{owner}/{repo}/commits")

    async def get_contributors(self, owner: str, repo: str) -> list[Any]:
        return await self.get_paginated(f"/repos/{owner}/{repo}/contributors")

    async def get_issues(self, owner: str, repo: str) -> list[Any]:
        return await self.get_paginated(
            f"/repos/{owner}/{repo}/issues",
            params={"state": "all"},
        )

    async def get_pull_requests(self, owner: str, repo: str) -> list[Any]:
        return await self.get_paginated(
            f"/repos/{owner}/{repo}/pulls",
            params={"state": "all"},
        )

    async def get_releases(self, owner: str, repo: str) -> list[Any]:
        return await self.get_paginated(f"/repos/{owner}/{repo}/releases")

    async def get_languages(self, owner: str, repo: str) -> dict[str, int]:
        return await self.get(f"/repos/{owner}/{repo}/languages")

    async def get_branches(self, owner: str, repo: str) -> list[Any]:
        return await self.get_paginated(f"/repos/{owner}/{repo}/branches")


github_client = GitHubClient(token=settings.GITHUB_TOKEN or None)
