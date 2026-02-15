"""
Posts API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from typing import List

from app.api.deps import get_current_active_user
from app.core.database import db
from app.schemas.post import PostResponse, PostList, PostFilter

router = APIRouter()


@router.get("/", response_model=PostList)
async def list_posts(
    job_id: str = None,
    limit: int = 50,
    current_user: dict = Depends(get_current_active_user)
):
    """List posts"""
    try:
        if job_id:
            posts = await db.get_posts_by_job(job_id, limit)
        else:
            # Get posts from all user jobs
            jobs = await db.get_jobs_by_user(current_user["id"], 100)
            posts = []
            for job in jobs:
                job_posts = await db.get_posts_by_job(job["id"], limit)
                posts.extend(job_posts)
        
        return PostList(posts=[PostResponse(**post) for post in posts], total=len(posts))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch posts"
        )


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(
    post_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Get post by ID"""
    # Implementation would fetch from database
    raise HTTPException(status_code=501, detail="Not implemented")
