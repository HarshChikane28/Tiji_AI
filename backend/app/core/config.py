"""
Core application configuration
"""
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings"""
    
    # App Settings
    APP_NAME: str = "Viral Content SaaS"
    VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=False, env="DEBUG")
    
    # Security
    SECRET_KEY: str = Field(..., env="SECRET_KEY")
    ALGORITHM: str = Field(default="HS256", env="ALGORITHM")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Supabase
    SUPABASE_URL: str = Field(..., env="SUPABASE_URL")
    SUPABASE_KEY: str = Field(..., env="SUPABASE_KEY")
    SUPABASE_SERVICE_KEY: str = Field(..., env="SUPABASE_SERVICE_KEY")
    
    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # Celery
    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/0", env="CELERY_BROKER_URL")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/0", env="CELERY_RESULT_BACKEND")
    
    # AI Services
    AI_PROVIDER: str = Field(default="openai", env="AI_PROVIDER")  # openai, anthropic, local
    OPENAI_API_KEY: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    OPENAI_MODEL: str = Field(default="gpt-4o-mini", env="OPENAI_MODEL")
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    ANTHROPIC_MODEL: str = Field(default="claude-sonnet-4-20250514", env="ANTHROPIC_MODEL")
    
    # Google Sheets
    GOOGLE_SHEETS_CREDENTIALS_PATH: Optional[str] = Field(default=None, env="GOOGLE_SHEETS_CREDENTIALS_PATH")
    
    # Scraping Configuration
    MAX_POSTS_PER_JOB: int = Field(default=100, env="MAX_POSTS_PER_JOB")
    SCRAPE_TIMEOUT: int = Field(default=300, env="SCRAPE_TIMEOUT")  # seconds
    CONCURRENT_SCRAPERS: int = Field(default=3, env="CONCURRENT_SCRAPERS")
    PLAYWRIGHT_HEADLESS: bool = Field(default=True, env="PLAYWRIGHT_HEADLESS")
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    RATE_LIMIT_PERIOD: int = Field(default=3600, env="RATE_LIMIT_PERIOD")  # 1 hour
    
    # CORS
    CORS_ORIGINS: list = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        env="CORS_ORIGINS"
    )
    
    # Monitoring
    SENTRY_DSN: Optional[str] = Field(default=None, env="SENTRY_DSN")
    
    @validator("CORS_ORIGINS", pre=True)
    def parse_cors_origins(cls, v):
        """Parse CORS origins from comma-separated string"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @validator("AI_PROVIDER")
    def validate_ai_provider(cls, v):
        """Validate AI provider choice"""
        valid_providers = ["openai", "anthropic", "local"]
        if v not in valid_providers:
            raise ValueError(f"AI_PROVIDER must be one of {valid_providers}")
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()


# Scraping platform configurations
PLATFORM_CONFIGS = {
    "instagram": {
        "base_url": "https://www.instagram.com",
        "profile_path": "/{username}/",
        "hashtag_path": "/explore/tags/{hashtag}/",
        "post_selector": "article",
        "video_selector": "video",
        "image_selector": "img",
        "caption_selector": "span",
        "likes_selector": "button span",
        "comments_selector": "li",
    },
    "twitter": {
        "base_url": "https://twitter.com",
        "profile_path": "/{username}",
        "hashtag_path": "/hashtag/{hashtag}",
        "post_selector": "article[data-testid='tweet']",
        "text_selector": "[data-testid='tweetText']",
        "likes_selector": "[data-testid='like']",
        "retweets_selector": "[data-testid='retweet']",
        "replies_selector": "[data-testid='reply']",
    },
    "linkedin": {
        "base_url": "https://www.linkedin.com",
        "profile_path": "/in/{username}",
        "feed_path": "/feed/",
        "post_selector": ".feed-shared-update-v2",
        "text_selector": ".feed-shared-text",
        "reactions_selector": ".social-details-social-counts",
        "comments_selector": ".comments-comment-item",
    }
}


# Sentiment analysis thresholds
SENTIMENT_THRESHOLDS = {
    "positive": 0.1,
    "negative": -0.1,
}


# Job status constants
class JobStatus:
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# Content types
class ContentType:
    PROFILE = "profile"
    HASHTAG = "hashtag"


# Platforms
class Platform:
    INSTAGRAM = "Instagram"
    TWITTER = "Twitter"
    LINKEDIN = "LinkedIn"
