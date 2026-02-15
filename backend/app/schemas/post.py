"""
Pydantic schemas for post and content-related operations
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime


class PostBase(BaseModel):
    """Base schema for post data"""
    post_url: str
    text: Optional[str] = None
    author: Optional[str] = None
    likes: int = 0
    comments: int = 0
    shares: int = 0
    views: int = 0
    engagement_score: float = 0.0
    sentiment: Optional[str] = None
    sentiment_score: Optional[float] = None
    media_urls: List[str] = Field(default_factory=list)
    hashtags: List[str] = Field(default_factory=list)
    published_at: Optional[datetime] = None


class PostCreate(PostBase):
    """Schema for creating a new post"""
    job_id: str
    user_id: str
    channel: str


class PostResponse(PostBase):
    """Schema for post response"""
    id: str
    job_id: str
    user_id: str
    channel: str
    created_at: datetime
    is_duplicate: bool = False
    
    class Config:
        from_attributes = True


class PostList(BaseModel):
    """Schema for list of posts"""
    posts: List[PostResponse]
    total: int
    
    class Config:
        from_attributes = True


class PostFilter(BaseModel):
    """Schema for filtering posts"""
    job_id: Optional[str] = None
    channel: Optional[str] = None
    min_engagement: Optional[float] = None
    sentiment: Optional[str] = None
    limit: int = Field(default=50, ge=1, le=500)
    offset: int = Field(default=0, ge=0)


class ContentGenerationRequest(BaseModel):
    """Schema for content generation request"""
    post_ids: List[str] = Field(..., min_items=1, max_items=10, description="IDs of posts to analyze")
    tone: Optional[str] = Field(default="professional", description="Tone of generated content")
    length: Optional[str] = Field(default="medium", description="Length of generated content")
    include_hashtags: bool = Field(default=True, description="Include hashtags in generated content")
    include_emojis: bool = Field(default=True, description="Include emojis in generated content")
    
    class Config:
        json_schema_extra = {
            "example": {
                "post_ids": ["post-123", "post-456"],
                "tone": "casual",
                "length": "medium",
                "include_hashtags": True,
                "include_emojis": True
            }
        }


class GeneratedContentResponse(BaseModel):
    """Schema for generated content response"""
    id: str
    user_id: str
    original_post_ids: List[str]
    generated_text: str
    tone: str
    length: str
    engagement_prediction: Optional[float] = None
    sentiment: Optional[str] = None
    hashtags: List[str] = Field(default_factory=list)
    created_at: datetime
    
    class Config:
        from_attributes = True


class GeneratedContentList(BaseModel):
    """Schema for list of generated content"""
    content: List[GeneratedContentResponse]
    total: int
    
    class Config:
        from_attributes = True


class SentimentAnalysisResult(BaseModel):
    """Schema for sentiment analysis result"""
    text: str
    sentiment: str  # positive, negative, neutral
    polarity: float  # -1 to 1
    subjectivity: float  # 0 to 1
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "This is an amazing product!",
                "sentiment": "positive",
                "polarity": 0.85,
                "subjectivity": 0.75
            }
        }


class DuplicateCheckRequest(BaseModel):
    """Schema for duplicate check request"""
    urls: List[str] = Field(..., min_items=1, max_items=100)
    
    class Config:
        json_schema_extra = {
            "example": {
                "urls": [
                    "https://www.instagram.com/p/ABC123/",
                    "https://twitter.com/user/status/123456"
                ]
            }
        }


class DuplicateCheckResponse(BaseModel):
    """Schema for duplicate check response"""
    url: str
    is_duplicate: bool
    existing_post_id: Optional[str] = None


class ExportRequest(BaseModel):
    """Schema for export request"""
    job_ids: List[str] = Field(..., min_items=1, description="Job IDs to export")
    format: str = Field(default="sheets", description="Export format: sheets, csv, json")
    sheet_id: Optional[str] = Field(default=None, description="Google Sheet ID for sheets export")
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_ids": ["job-123", "job-456"],
                "format": "sheets",
                "sheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms"
            }
        }


class ExportResponse(BaseModel):
    """Schema for export response"""
    success: bool
    message: str
    url: Optional[str] = None
    format: str
    total_records: int
