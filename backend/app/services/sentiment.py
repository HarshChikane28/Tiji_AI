"""
Sentiment analysis service using TextBlob
"""
from textblob import TextBlob
from typing import Dict, List
import logging

from app.core.config import SENTIMENT_THRESHOLDS

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Sentiment analysis using TextBlob"""
    
    def __init__(self):
        self.positive_threshold = SENTIMENT_THRESHOLDS["positive"]
        self.negative_threshold = SENTIMENT_THRESHOLDS["negative"]
    
    def analyze(self, text: str) -> Dict:
        """
        Analyze sentiment of text
        
        Returns:
            Dict with sentiment, polarity, and subjectivity scores
        """
        if not text:
            return {
                "sentiment": "neutral",
                "polarity": 0.0,
                "subjectivity": 0.0
            }
        
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            subjectivity = blob.sentiment.subjectivity
            
            # Determine sentiment category
            if polarity >= self.positive_threshold:
                sentiment = "positive"
            elif polarity <= self.negative_threshold:
                sentiment = "negative"
            else:
                sentiment = "neutral"
            
            return {
                "sentiment": sentiment,
                "polarity": round(polarity, 2),
                "subjectivity": round(subjectivity, 2)
            }
        
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return {
                "sentiment": "neutral",
                "polarity": 0.0,
                "subjectivity": 0.0
            }
    
    def batch_analyze(self, texts: List[str]) -> List[Dict]:
        """Analyze sentiment for multiple texts"""
        return [self.analyze(text) for text in texts]
    
    def get_dominant_sentiment(self, texts: List[str]) -> str:
        """Get dominant sentiment from multiple texts"""
        results = self.batch_analyze(texts)
        
        sentiment_counts = {
            "positive": 0,
            "negative": 0,
            "neutral": 0
        }
        
        for result in results:
            sentiment_counts[result["sentiment"]] += 1
        
        return max(sentiment_counts, key=sentiment_counts.get)


# Global sentiment analyzer instance
sentiment_analyzer = SentimentAnalyzer()
