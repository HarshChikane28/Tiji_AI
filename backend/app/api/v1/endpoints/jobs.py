"""
Jobs API endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends
from typing import List

from app.api.deps import get_current_active_user
from app.core.database import db
from app.schemas.job import JobCreate, JobResponse, JobList
from app.tasks.scraping import scrape_social_media

router = APIRouter()


@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_data: JobCreate,
    current_user: dict = Depends(get_current_active_user)
):
    """Create a new scraping job"""
    try:
        # Create job in database
        job = await db.create_job(
            user_id=current_user["id"],
            job_data=job_data.dict()
        )
        
        # Start scraping task asynchronously
        scrape_social_media.delay(
            job_id=job["id"],
            user_id=current_user["id"],
            channel=job_data.channel,
            content_type=job_data.content_type,
            target=job_data.target,
            num_posts=job_data.num_posts
        )
        
        return JobResponse(**job)
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create job: {str(e)}"
        )


@router.get("/", response_model=JobList)
async def list_jobs(
    limit: int = 50,
    current_user: dict = Depends(get_current_active_user)
):
    """List all jobs for current user"""
    try:
        jobs = await db.get_jobs_by_user(current_user["id"], limit)
        return JobList(jobs=[JobResponse(**job) for job in jobs], total=len(jobs))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch jobs"
        )


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Get job by ID"""
    job = await db.get_job_by_id(job_id, current_user["id"])
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    return JobResponse(**job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_job(
    job_id: str,
    current_user: dict = Depends(get_current_active_user)
):
    """Cancel a job"""
    job = await db.get_job_by_id(job_id, current_user["id"])
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if job["status"] in ["completed", "failed", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job cannot be cancelled"
        )
    
    await db.update_job_status(job_id, "cancelled")
    return None
