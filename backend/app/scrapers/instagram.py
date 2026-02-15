"""
Instagram scraper implementation
"""
import asyncio
from typing import List, Dict
import logging
from datetime import datetime

from app.scrapers.base import BaseScraper
from app.core.config import PLATFORM_CONFIGS

logger = logging.getLogger(__name__)


class InstagramScraper(BaseScraper):
    """Instagram scraper using Playwright"""
    
    def __init__(self):
        super().__init__("Instagram")
        self.config = PLATFORM_CONFIGS["instagram"]
        self.base_url = self.config["base_url"]
    
    async def scrape_profile(self, username: str, num_posts: int = 10) -> List[Dict]:
        """Scrape posts from an Instagram profile"""
        posts = []
        
        try:
            # Navigate to profile
            profile_url = f"{self.base_url}/{username}/"
            logger.info(f"Navigating to {profile_url}")
            
            await self.page.goto(profile_url, wait_until="networkidle")
            await self.handle_popup()
            await self.wait_for_load()
            
            # Scroll to load posts
            await self.scroll_page(scroll_count=5)
            
            # Get page content
            content = await self.page.content()
            soup = self.parse_html(content)
            
            # Find all post links
            post_links = []
            articles = soup.find_all('article')
            
            for article in articles:
                links = article.find_all('a', href=True)
                for link in links:
                    href = link['href']
                    if '/p/' in href or '/reel/' in href:
                        full_url = f"{self.base_url}{href}" if not href.startswith('http') else href
                        if full_url not in post_links:
                            post_links.append(full_url)
                            if len(post_links) >= num_posts:
                                break
                if len(post_links) >= num_posts:
                    break
            
            logger.info(f"Found {len(post_links)} post links")
            
            # Scrape individual posts
            for post_url in post_links[:num_posts]:
                try:
                    post_data = await self.scrape_single_post(post_url, username)
                    if post_data:
                        posts.append(post_data)
                    await asyncio.sleep(2)  # Rate limiting
                except Exception as e:
                    logger.error(f"Error scraping post {post_url}: {e}")
                    continue
            
            return posts
        
        except Exception as e:
            logger.error(f"Error scraping Instagram profile: {e}")
            return posts
    
    async def scrape_hashtag(self, hashtag: str, num_posts: int = 10) -> List[Dict]:
        """Scrape posts from an Instagram hashtag"""
        posts = []
        
        try:
            # Navigate to hashtag page
            hashtag_url = f"{self.base_url}/explore/tags/{hashtag}/"
            logger.info(f"Navigating to {hashtag_url}")
            
            await self.page.goto(hashtag_url, wait_until="networkidle")
            await self.handle_popup()
            await self.wait_for_load()
            
            # Scroll to load posts
            await self.scroll_page(scroll_count=5)
            
            # Get page content
            content = await self.page.content()
            soup = self.parse_html(content)
            
            # Find all post links
            post_links = []
            articles = soup.find_all('article')
            
            for article in articles:
                links = article.find_all('a', href=True)
                for link in links:
                    href = link['href']
                    if '/p/' in href or '/reel/' in href:
                        full_url = f"{self.base_url}{href}" if not href.startswith('http') else href
                        if full_url not in post_links:
                            post_links.append(full_url)
                            if len(post_links) >= num_posts:
                                break
                if len(post_links) >= num_posts:
                    break
            
            logger.info(f"Found {len(post_links)} post links")
            
            # Scrape individual posts
            for post_url in post_links[:num_posts]:
                try:
                    post_data = await self.scrape_single_post(post_url)
                    if post_data:
                        posts.append(post_data)
                    await asyncio.sleep(2)  # Rate limiting
                except Exception as e:
                    logger.error(f"Error scraping post {post_url}: {e}")
                    continue
            
            return posts
        
        except Exception as e:
            logger.error(f"Error scraping Instagram hashtag: {e}")
            return posts
    
    async def scrape_single_post(self, post_url: str, author: str = None) -> Dict:
        """Scrape a single Instagram post"""
        try:
            await self.page.goto(post_url, wait_until="networkidle")
            await self.wait_for_load()
            
            # Get page content
            content = await self.page.content()
            soup = self.parse_html(content)
            
            # Extract post data
            post_data = {
                "post_url": post_url,
                "channel": "Instagram",
                "text": None,
                "author": author,
                "likes": 0,
                "comments": 0,
                "shares": 0,
                "views": 0,
                "media_urls": [],
                "hashtags": [],
                "published_at": None
            }
            
            # Extract caption text
            caption_elements = soup.find_all('span', class_=lambda c: c and 'x193iq5w' in c)
            if caption_elements:
                caption = ' '.join([elem.get_text() for elem in caption_elements])
                post_data["text"] = self.clean_text(caption)
                post_data["hashtags"] = self.extract_hashtags(caption)
            
            # Extract author if not provided
            if not post_data["author"]:
                author_elem = soup.find('a', class_=lambda c: c and 'x1i10hfl' in c)
                if author_elem:
                    post_data["author"] = author_elem.get_text().strip()
            
            # Extract likes
            likes_elements = soup.find_all('button', class_=lambda c: c and 'x1i10hfl' in c)
            for elem in likes_elements:
                text = elem.get_text()
                if 'like' in text.lower():
                    post_data["likes"] = self.extract_number(text)
                    break
            
            # Extract comments
            comments_elements = soup.find_all('span', class_=lambda c: c and 'x193iq5w' in c)
            for elem in comments_elements:
                text = elem.get_text()
                if 'comment' in text.lower():
                    post_data["comments"] = self.extract_number(text)
                    break
            
            # Extract media URLs
            img_elements = soup.find_all('img')
            for img in img_elements:
                src = img.get('src', '')
                if 'instagram' in src and 'fbcdn.net' in src:
                    post_data["media_urls"].append(src)
            
            video_elements = soup.find_all('video')
            for video in video_elements:
                src = video.get('src', '')
                if src:
                    post_data["media_urls"].append(src)
            
            # Calculate engagement score
            post_data["engagement_score"] = self.calculate_engagement_score(
                post_data["likes"],
                post_data["comments"],
                post_data["shares"],
                post_data["views"]
            )
            
            return post_data
        
        except Exception as e:
            logger.error(f"Error scraping single post: {e}")
            return None
