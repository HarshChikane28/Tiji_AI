"""
LinkedIn scraper implementation
"""
import asyncio
from typing import List, Dict
import logging

from app.scrapers.base import BaseScraper
from app.core.config import PLATFORM_CONFIGS

logger = logging.getLogger(__name__)


class LinkedInScraper(BaseScraper):
    """LinkedIn scraper using Playwright"""
    
    def __init__(self):
        super().__init__("LinkedIn")
        self.config = PLATFORM_CONFIGS["linkedin"]
        self.base_url = self.config["base_url"]
    
    async def scrape_profile(self, username: str, num_posts: int = 10) -> List[Dict]:
        """Scrape posts from a LinkedIn profile"""
        posts = []
        
        try:
            profile_url = f"{self.base_url}/in/{username}"
            await self.page.goto(profile_url, wait_until="networkidle")
            await self.handle_popup()
            await self.scroll_page(scroll_count=5)
            
            content = await self.page.content()
            soup = self.parse_html(content)
            
            post_elements = soup.find_all('div', class_='feed-shared-update-v2')[:num_posts]
            
            for post_elem in post_elements:
                post_data = self.extract_post_data(post_elem, username)
                if post_data:
                    posts.append(post_data)
            
            return posts
        except Exception as e:
            logger.error(f"Error scraping LinkedIn profile: {e}")
            return posts
    
    async def scrape_hashtag(self, hashtag: str, num_posts: int = 10) -> List[Dict]:
        """Scrape posts from a LinkedIn hashtag (search)"""
        posts = []
        
        try:
            search_url = f"{self.base_url}/feed/hashtag/{hashtag}"
            await self.page.goto(search_url, wait_until="networkidle")
            await self.handle_popup()
            await self.scroll_page(scroll_count=5)
            
            content = await self.page.content()
            soup = self.parse_html(content)
            
            post_elements = soup.find_all('div', class_='feed-shared-update-v2')[:num_posts]
            
            for post_elem in post_elements:
                post_data = self.extract_post_data(post_elem)
                if post_data:
                    posts.append(post_data)
            
            return posts
        except Exception as e:
            logger.error(f"Error scraping LinkedIn hashtag: {e}")
            return posts
    
    def extract_post_data(self, post_elem, author: str = None) -> Dict:
        """Extract data from post element"""
        try:
            # Extract text
            text_elem = post_elem.find('div', class_='feed-shared-text')
            text = text_elem.get_text() if text_elem else ""
            
            # Extract reactions
            reactions_elem = post_elem.find('span', class_='social-details-social-counts')
            reactions = self.extract_number(reactions_elem.get_text() if reactions_elem else "0")
            
            # Extract comments
            comments_elem = post_elem.find('button', attrs={'aria-label': lambda x: x and 'comment' in x.lower()})
            comments = self.extract_number(comments_elem.get_text() if comments_elem else "0")
            
            post_data = {
                "post_url": f"{self.base_url}/feed/update/placeholder",
                "channel": "LinkedIn",
                "text": self.clean_text(text),
                "author": author,
                "likes": reactions,
                "comments": comments,
                "shares": 0,
                "views": 0,
                "media_urls": [],
                "hashtags": self.extract_hashtags(text),
                "engagement_score": self.calculate_engagement_score(reactions, comments)
            }
            
            return post_data
        except Exception as e:
            logger.error(f"Error extracting LinkedIn post data: {e}")
            return None
