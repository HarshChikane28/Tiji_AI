"""
API v1 router
"""
from fastapi import APIRouter

from app.api.v1.endpoints import auth, jobs, posts, content

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
api_router.include_router(posts.router, prefix="/posts", tags=["posts"])
api_router.include_router(content.router, prefix="/content", tags=["content"])
