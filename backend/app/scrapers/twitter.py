"""
Twitter/X scraper implementation
"""
import asyncio
from typing import List, Dict
import logging

from app.scrapers.base import BaseScraper
from app.core.config import PLATFORM_CONFIGS

logger = logging.getLogger(__name__)


class TwitterScraper(BaseScraper):
    """Twitter scraper using Playwright"""
    
    def __init__(self):
        super().__init__("Twitter")
        self.config = PLATFORM_CONFIGS["twitter"]
        self.base_url = self.config["base_url"]
    
    async def scrape_profile(self, username: str, num_posts: int = 10) -> List[Dict]:
        """Scrape tweets from a Twitter profile"""
        posts = []
        
        try:
            profile_url = f"{self.base_url}/{username}"
            await self.page.goto(profile_url, wait_until="networkidle")
            await self.handle_popup()
            await self.scroll_page(scroll_count=5)
            
            content = await self.page.content()
            soup = self.parse_html(content)
            
            tweets = soup.find_all('article', attrs={'data-testid': 'tweet'})[:num_posts]
            
            for tweet in tweets:
                post_data = self.extract_tweet_data(tweet, username)
                if post_data:
                    posts.append(post_data)
            
            return posts
        except Exception as e:
            logger.error(f"Error scraping Twitter profile: {e}")
            return posts
    
    async def scrape_hashtag(self, hashtag: str, num_posts: int = 10) -> List[Dict]:
        """Scrape tweets from a hashtag"""
        posts = []
        
        try:
            hashtag_url = f"{self.base_url}/hashtag/{hashtag}"
            await self.page.goto(hashtag_url, wait_until="networkidle")
            await self.handle_popup()
            await self.scroll_page(scroll_count=5)
            
            content = await self.page.content()
            soup = self.parse_html(content)
            
            tweets = soup.find_all('article', attrs={'data-testid': 'tweet'})[:num_posts]
            
            for tweet in tweets:
                post_data = self.extract_tweet_data(tweet)
                if post_data:
                    posts.append(post_data)
            
            return posts
        except Exception as e:
            logger.error(f"Error scraping Twitter hashtag: {e}")
            return posts
    
    def extract_tweet_data(self, tweet_elem, author: str = None) -> Dict:
        """Extract data from tweet element"""
        try:
            # Extract text
            text_elem = tweet_elem.find('div', attrs={'data-testid': 'tweetText'})
            text = text_elem.get_text() if text_elem else ""
            
            # Extract metrics
            likes = self.extract_number(tweet_elem.find('div', attrs={'data-testid': 'like'}).get_text() if tweet_elem.find('div', attrs={'data-testid': 'like'}) else "0")
            retweets = self.extract_number(tweet_elem.find('div', attrs={'data-testid': 'retweet'}).get_text() if tweet_elem.find('div', attrs={'data-testid': 'retweet'}) else "0")
            replies = self.extract_number(tweet_elem.find('div', attrs={'data-testid': 'reply'}).get_text() if tweet_elem.find('div', attrs={'data-testid': 'reply'}) else "0")
            
            # Build post data
            post_data = {
                "post_url": f"{self.base_url}/status/placeholder",
                "channel": "Twitter",
                "text": self.clean_text(text),
                "author": author,
                "likes": likes,
                "comments": replies,
                "shares": retweets,
                "views": 0,
                "media_urls": [],
                "hashtags": self.extract_hashtags(text),
                "engagement_score": self.calculate_engagement_score(likes, replies, retweets)
            }
            
            return post_data
        except Exception as e:
            logger.error(f"Error extracting tweet data: {e}")
            return None
