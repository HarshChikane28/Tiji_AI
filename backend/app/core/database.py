"""
Database configuration and Supabase client
"""
from supabase import create_client, Client
from app.core.config import settings
from typing import Optional, Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class Database:
    """Database handler for Supabase operations"""
    
    def __init__(self):
        self.client: Optional[Client] = None
        self.service_client: Optional[Client] = None

        credentials_available = all((
            settings.SUPABASE_URL,
            settings.SUPABASE_KEY,
            settings.SUPABASE_SERVICE_KEY,
        ))

        if settings.SUPABASE_ENABLED and credentials_available:
            self.client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
            self.service_client = create_client(
                settings.SUPABASE_URL,
                settings.SUPABASE_SERVICE_KEY
            )
        else:
            logger.warning(
                "Supabase is disabled. Set SUPABASE_ENABLED=true and provide "
                "all Supabase credentials to enable database features."
            )
    
    async def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email"""
        try:
            response = self.service_client.table("users") \
                .select("*") \
                .eq("email", email) \
                .single() \
                .execute()
            return response.data if response.data else None
        except Exception as e:
            logger.error(f"Error getting user by email: {e}")
            return None
    
    async def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        try:
            response = self.service_client.table("users") \
                .select("*") \
                .eq("id", user_id) \
                .single() \
                .execute()
            return response.data if response.data else None
        except Exception as e:
            logger.error(f"Error getting user by ID: {e}")
            return None
    
    async def create_user(self, email: str, hashed_password: str, full_name: str = None) -> Dict:
        """Create new user"""
        try:
            data = {
                "email": email,
                "password_hash": hashed_password,
                "full_name": full_name,
                "is_active": True
            }
            response = self.service_client.table("users").insert(data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            raise
    
    async def create_job(self, user_id: str, job_data: Dict) -> Dict:
        """Create new scraping job"""
        try:
            data = {
                "user_id": user_id,
                "channel": job_data.get("channel"),
                "content_type": job_data.get("content_type"),
                "target": job_data.get("target"),
                "num_posts": job_data.get("num_posts", 10),
                "status": "pending"
            }
            response = self.service_client.table("jobs").insert(data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error creating job: {e}")
            raise
    
    async def get_jobs_by_user(self, user_id: str, limit: int = 50) -> List[Dict]:
        """Get all jobs for a user"""
        try:
            response = self.service_client.table("jobs") \
                .select("*") \
                .eq("user_id", user_id) \
                .order("created_at", desc=True) \
                .limit(limit) \
                .execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Error getting jobs: {e}")
            return []
    
    async def get_job_by_id(self, job_id: str, user_id: str) -> Optional[Dict]:
        """Get job by ID"""
        try:
            response = self.service_client.table("jobs") \
                .select("*") \
                .eq("id", job_id) \
                .eq("user_id", user_id) \
                .single() \
                .execute()
            return response.data if response.data else None
        except Exception as e:
            logger.error(f"Error getting job: {e}")
            return None
    
    async def update_job_status(self, job_id: str, status: str, error_message: str = None) -> bool:
        """Update job status"""
        try:
            data = {"status": status}
            if error_message:
                data["error_message"] = error_message
            if status == "completed":
                data["completed_at"] = "now()"
            
            self.service_client.table("jobs").update(data).eq("id", job_id).execute()
            return True
        except Exception as e:
            logger.error(f"Error updating job status: {e}")
            return False
    
    async def create_post(self, post_data: Dict) -> Dict:
        """Create scraped post record"""
        try:
            response = self.service_client.table("posts").insert(post_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error creating post: {e}")
            raise
    
    async def bulk_create_posts(self, posts: List[Dict]) -> List[Dict]:
        """Create multiple posts at once"""
        try:
            response = self.service_client.table("posts").insert(posts).execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Error bulk creating posts: {e}")
            raise
    
    async def get_posts_by_job(self, job_id: str, limit: int = 100) -> List[Dict]:
        """Get all posts for a job"""
        try:
            response = self.service_client.table("posts") \
                .select("*") \
                .eq("job_id", job_id) \
                .order("engagement_score", desc=True) \
                .limit(limit) \
                .execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Error getting posts: {e}")
            return []

    async def get_posts_by_ids(self, post_ids: List[str], user_id: str) -> List[Dict]:
        """Get selected posts belonging to the current user."""
        if not post_ids:
            return []
        try:
            response = self.service_client.table("posts") \
                .select("*") \
                .in_("id", post_ids) \
                .eq("user_id", user_id) \
                .execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Error getting posts by IDs: {e}")
            return []
    
    async def check_duplicate_post(self, url: str, user_id: str) -> bool:
        """Check if post URL already exists"""
        try:
            response = self.service_client.table("posts") \
                .select("id") \
                .eq("post_url", url) \
                .eq("user_id", user_id) \
                .execute()
            return len(response.data) > 0 if response.data else False
        except Exception as e:
            logger.error(f"Error checking duplicate: {e}")
            return False
    
    async def create_generated_content(self, content_data: Dict) -> Dict:
        """Create generated content record"""
        try:
            response = self.service_client.table("generated_content").insert(content_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            logger.error(f"Error creating generated content: {e}")
            raise
    
    async def get_generated_content_by_user(self, user_id: str, limit: int = 50) -> List[Dict]:
        """Get all generated content for user"""
        try:
            response = self.service_client.table("generated_content") \
                .select("*") \
                .eq("user_id", user_id) \
                .order("created_at", desc=True) \
                .limit(limit) \
                .execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Error getting generated content: {e}")
            return []


# Global database instance
db = Database()
