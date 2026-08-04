from fastapi import APIRouter

from app.domains.repository.router import router as repository_router
from app.domains.commit.router import router as commit_router
from app.domains.contributor.router import router as contributor_router
from app.domains.issue.router import router as issue_router
from app.domains.pull_request.router import router as pull_request_router
from app.domains.release.router import router as release_router
from app.domains.language.router import router as language_router

api_router = APIRouter(prefix="/api/v1/repositories")

api_router.include_router(repository_router)
api_router.include_router(commit_router)
api_router.include_router(contributor_router)
api_router.include_router(issue_router)
api_router.include_router(pull_request_router)
api_router.include_router(release_router)
api_router.include_router(language_router)
