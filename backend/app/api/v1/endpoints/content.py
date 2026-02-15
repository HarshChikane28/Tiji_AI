"""
Content generation API endpoints
"""
from fastapi import APIRouter, HTTPException, Depends

from app.api.deps import get_current_active_user
from app.core.database import db
from app.schemas.post import ContentGenerationRequest, GeneratedContentResponse, GeneratedContentList
from app.services.ai_content import content_generator

router = APIRouter()


@router.post("/generate", response_model=GeneratedContentResponse, status_code=201)
async def generate_content(
    request: ContentGenerationRequest,
    current_user: dict = Depends(get_current_active_user)
):
    """Generate viral content from posts"""
    try:
        # Fetch posts
        posts = []
        for post_id in request.post_ids:
            # In real implementation, fetch from database
            pass
        
        if not posts:
            raise HTTPException(
                status_code=404,
                detail="No posts found"
            )
        
        # Generate content
        result = await content_generator.generate_content(
            posts=posts,
            tone=request.tone,
            length=request.length,
            include_hashtags=request.include_hashtags,
            include_emojis=request.include_emojis
        )
        
        # Save to database
        content_data = {
            "user_id": current_user["id"],
            "original_post_ids": request.post_ids,
            **result
        }
        
        saved_content = await db.create_generated_content(content_data)
        
        return GeneratedContentResponse(**saved_content)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate content: {str(e)}"
        )


@router.get("/", response_model=GeneratedContentList)
async def list_generated_content(
    limit: int = 50,
    current_user: dict = Depends(get_current_active_user)
):
    """List generated content"""
    try:
        content = await db.get_generated_content_by_user(current_user["id"], limit)
        return GeneratedContentList(
            content=[GeneratedContentResponse(**c) for c in content],
            total=len(content)
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch content"
        )
