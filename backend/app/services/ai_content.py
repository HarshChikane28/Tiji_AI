"""
AI content generation service
"""
from typing import List, Dict
import logging
import httpx

from app.core.config import settings
from app.services.sentiment import sentiment_analyzer

logger = logging.getLogger(__name__)


class AIContentGenerator:
    """AI-powered content generation"""
    
    def __init__(self):
        self.provider = settings.AI_PROVIDER
        
        if self.provider == "gemini" and settings.GEMINI_API_KEY:
            self.client = True
            self.model = settings.GEMINI_MODEL
        else:
            logger.warning("No Gemini API key configured, using rule-based generation")
            self.client = None
    
    async def generate_content(
        self,
        posts: List[Dict],
        tone: str = "professional",
        length: str = "medium",
        include_hashtags: bool = True,
        include_emojis: bool = True
    ) -> Dict:
        """
        Generate viral content based on analyzed posts
        
        Args:
            posts: List of post data dictionaries
            tone: Tone of content (professional, casual, funny, inspiring)
            length: Length of content (short, medium, long)
            include_hashtags: Whether to include hashtags
            include_emojis: Whether to include emojis
            
        Returns:
            Dict with generated content and metadata
        """
        try:
            # Analyze sentiment of all posts
            texts = [post.get("text", "") for post in posts if post.get("text")]
            dominant_sentiment = sentiment_analyzer.get_dominant_sentiment(texts)
            
            # Extract common themes
            all_hashtags = []
            for post in posts:
                all_hashtags.extend(post.get("hashtags", []))
            
            # Get most common hashtags
            from collections import Counter
            hashtag_counts = Counter(all_hashtags)
            top_hashtags = [tag for tag, _ in hashtag_counts.most_common(10)]
            
            # Create prompt
            prompt = self._create_prompt(
                posts=posts,
                tone=tone,
                length=length,
                dominant_sentiment=dominant_sentiment,
                top_hashtags=top_hashtags,
                include_hashtags=include_hashtags,
                include_emojis=include_emojis
            )
            
            # Generate content
            if self.client and self.provider == "gemini":
                generated_text = await self._generate_with_gemini(prompt)
            else:
                generated_text = self._generate_rule_based(posts, tone, length)
            
            # Calculate engagement prediction
            avg_engagement = sum(post.get("engagement_score", 0) for post in posts) / max(len(posts), 1)
            
            return {
                "generated_text": generated_text,
                "tone": tone,
                "length": length,
                "dominant_sentiment": dominant_sentiment,
                "hashtags": top_hashtags if include_hashtags else [],
                "engagement_prediction": round(avg_engagement * 1.2, 2),  # Optimistic prediction
                "sentiment": dominant_sentiment
            }
        
        except Exception as e:
            logger.error(f"Error generating content: {e}")
            raise
    
    def _create_prompt(
        self,
        posts: List[Dict],
        tone: str,
        length: str,
        dominant_sentiment: str,
        top_hashtags: List[str],
        include_hashtags: bool,
        include_emojis: bool
    ) -> str:
        """Create AI prompt"""
        
        # Sample post texts
        post_samples = "\n".join([
            f"- {post.get('text', '')[:200]}..." 
            for post in posts[:5] if post.get('text')
        ])
        
        length_guide = {
            "short": "1-2 sentences (under 100 characters)",
            "medium": "2-3 sentences (100-200 characters)",
            "long": "3-5 sentences (200-400 characters)"
        }
        
        prompt = f"""Based on these viral social media posts:

{post_samples}

Create a new viral post with:
- Tone: {tone}
- Length: {length_guide[length]}
- Sentiment: {dominant_sentiment}
- Include emojis: {include_emojis}
- Include hashtags: {include_hashtags}

Top hashtags to consider: {', '.join(['#' + tag for tag in top_hashtags[:5]])}

Generate engaging content that combines the best elements of these posts."""

        return prompt
    
    async def _generate_with_gemini(self, prompt: str) -> str:
        """Generate content using Google's Gemini generateContent API."""
        try:
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{self.model}:generateContent"
            )
            payload = {
                "systemInstruction": {
                    "parts": [{"text": "You are a social media content expert who creates viral posts."}]
                },
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.8, "maxOutputTokens": 500},
            }
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    url,
                    params={"key": settings.GEMINI_API_KEY},
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
            candidates = data.get("candidates", [])
            if not candidates:
                raise RuntimeError("Gemini returned no candidates")
            parts = candidates[0].get("content", {}).get("parts", [])
            text = "".join(part.get("text", "") for part in parts).strip()
            if not text:
                raise RuntimeError("Gemini returned an empty response")
            return text
        except Exception as e:
            logger.error(f"Gemini generation error: {e}")
            raise
    
    def _generate_rule_based(self, posts: List[Dict], tone: str, length: str) -> str:
        """Fallback rule-based generation"""
        # Get most engaged post
        posts_sorted = sorted(posts, key=lambda x: x.get("engagement_score", 0), reverse=True)
        top_post = posts_sorted[0] if posts_sorted else {}
        
        text = top_post.get("text", "Check out this amazing content!")
        
        # Truncate based on length
        if length == "short":
            text = text[:100]
        elif length == "medium":
            text = text[:200]
        else:
            text = text[:400]
        
        return text


# Global content generator instance
content_generator = AIContentGenerator()
