"""
Pydantic schemas for job-related operations
"""
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from enum import Enum


class ChannelEnum(str, Enum):
    """Supported social media platforms"""
    INSTAGRAM = "Instagram"
    TWITTER = "Twitter"
    LINKEDIN = "LinkedIn"


class ContentTypeEnum(str, Enum):
    """Type of content to scrape"""
    PROFILE = "profile"
    HASHTAG = "hashtag"


class JobStatusEnum(str, Enum):
    """Job status options"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobCreate(BaseModel):
    """Schema for creating a new scraping job"""
    channel: ChannelEnum = Field(..., description="Social media platform")
    content_type: ContentTypeEnum = Field(..., description="Type of content to scrape")
    target: str = Field(..., description="Username, hashtag, or profile URL", min_length=1, max_length=200)
    num_posts: int = Field(default=10, ge=1, le=100, description="Number of posts to scrape")
    
    @validator("target")
    def clean_target(cls, v, values):
        """Clean and validate target input"""
        if not v:
            raise ValueError("Target cannot be empty")
        
        # Remove @ and # symbols
        v = v.strip().lstrip('@').lstrip('#')
        
        # Remove spaces
        v = v.replace(" ", "")
        
        # Validate based on content type
        if "content_type" in values:
            content_type = values["content_type"]
            
            if content_type == ContentTypeEnum.PROFILE:
                # Username validation
                if not v.replace("_", "").replace(".", "").isalnum():
                    raise ValueError("Invalid username format")
            
            elif content_type == ContentTypeEnum.HASHTAG:
                # Hashtag validation
                if not v.replace("_", "").isalnum():
                    raise ValueError("Invalid hashtag format")
        
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "channel": "Instagram",
                "content_type": "profile",
                "target": "natgeo",
                "num_posts": 20
            }
        }


class JobResponse(BaseModel):
    """Schema for job response"""
    id: str
    user_id: str
    channel: str
    content_type: str
    target: str
    num_posts: int
    status: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    total_posts_scraped: int = 0
    
    class Config:
        from_attributes = True


class JobUpdate(BaseModel):
    """Schema for updating job status"""
    status: JobStatusEnum
    error_message: Optional[str] = None
    total_posts_scraped: Optional[int] = None


class JobList(BaseModel):
    """Schema for list of jobs"""
    jobs: list[JobResponse]
    total: int
    
    class Config:
        from_attributes = True
