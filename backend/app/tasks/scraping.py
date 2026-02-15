"""
Celery tasks for background processing
"""
from celery import Celery
import asyncio
import logging

from app.core.config import settings
from app.core.database import db
from app.scrapers.instagram import InstagramScraper
from app.scrapers.twitter import TwitterScraper
from app.scrapers.linkedin import LinkedInScraper
from app.services.sentiment import sentiment_analyzer

logger = logging.getLogger(__name__)

# Initialize Celery
celery_app = Celery(
    "viral_content_tasks",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)


@celery_app.task(name="scrape_social_media")
def scrape_social_media(job_id: str, user_id: str, channel: str, content_type: str, target: str, num_posts: int):
    """
    Background task to scrape social media
    """
    logger.info(f"Starting scraping job {job_id} for {channel}")
    
    try:
        # Update job status to running
        asyncio.run(db.update_job_status(job_id, "running"))
        
        # Select appropriate scraper
        if channel == "Instagram":
            scraper = InstagramScraper()
        elif channel == "Twitter":
            scraper = TwitterScraper()
        elif channel == "LinkedIn":
            scraper = LinkedInScraper()
        else:
            raise ValueError(f"Unknown channel: {channel}")
        
        # Scrape posts
        posts = asyncio.run(scraper.scrape(target, content_type, num_posts))
        
        # Process and save posts
        saved_posts = []
        for post_data in posts:
            # Add sentiment analysis
            if post_data.get("text"):
                sentiment_result = sentiment_analyzer.analyze(post_data["text"])
                post_data.update({
                    "sentiment": sentiment_result["sentiment"],
                    "sentiment_score": sentiment_result["polarity"]
                })
            
            # Add job and user IDs
            post_data["job_id"] = job_id
            post_data["user_id"] = user_id
            
            # Check for duplicates
            is_duplicate = asyncio.run(
                db.check_duplicate_post(post_data["post_url"], user_id)
            )
            post_data["is_duplicate"] = is_duplicate
            
            # Save post
            if not is_duplicate:
                saved_post = asyncio.run(db.create_post(post_data))
                saved_posts.append(saved_post)
        
        # Update job status to completed
        asyncio.run(db.update_job_status(job_id, "completed"))
        
        logger.info(f"Completed scraping job {job_id}: {len(saved_posts)} posts saved")
        
        return {
            "job_id": job_id,
            "status": "completed",
            "total_posts": len(saved_posts)
        }
    
    except Exception as e:
        logger.error(f"Error in scraping job {job_id}: {e}")
        asyncio.run(db.update_job_status(job_id, "failed", str(e)))
        return {
            "job_id": job_id,
            "status": "failed",
            "error": str(e)
        }
