"""
Base scraper class with common functionality for all platforms
"""
import asyncio
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime
import logging
from playwright.async_api import async_playwright, Page, Browser, BrowserContext
from bs4 import BeautifulSoup
import re

from app.core.config import settings

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Base scraper class that all platform scrapers inherit from"""
    
    def __init__(self, platform: str):
        self.platform = platform
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.playwright = None
    
    async def initialize(self):
        """Initialize browser and context"""
        try:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=settings.PLAYWRIGHT_HEADLESS
            )
            self.context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            self.page = await self.context.new_page()
            logger.info(f"Initialized browser for {self.platform}")
        except Exception as e:
            logger.error(f"Error initializing browser: {e}")
            raise
    
    async def close(self):
        """Close browser and cleanup"""
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            logger.info(f"Closed browser for {self.platform}")
        except Exception as e:
            logger.error(f"Error closing browser: {e}")
    
    async def wait_for_load(self, timeout: int = 10000):
        """Wait for page to load"""
        try:
            await self.page.wait_for_load_state("networkidle", timeout=timeout)
            await asyncio.sleep(1)  # Additional wait for dynamic content
        except Exception as e:
            logger.warning(f"Timeout waiting for page load: {e}")
    
    async def scroll_page(self, scroll_count: int = 3):
        """Scroll page to load more content"""
        try:
            for _ in range(scroll_count):
                await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await asyncio.sleep(2)
        except Exception as e:
            logger.warning(f"Error scrolling page: {e}")
    
    def parse_html(self, html: str) -> BeautifulSoup:
        """Parse HTML with BeautifulSoup"""
        return BeautifulSoup(html, 'html.parser')
    
    def extract_number(self, text: str) -> int:
        """Extract number from text (e.g., '1.2K' -> 1200)"""
        if not text:
            return 0
        
        text = text.strip().upper()
        
        # Remove common formatting
        text = text.replace(',', '').replace('.', '')
        
        # Handle K (thousands)
        if 'K' in text:
            try:
                number = float(text.replace('K', '').strip())
                return int(number * 1000)
            except ValueError:
                return 0
        
        # Handle M (millions)
        elif 'M' in text:
            try:
                number = float(text.replace('M', '').strip())
                return int(number * 1000000)
            except ValueError:
                return 0
        
        # Handle B (billions)
        elif 'B' in text:
            try:
                number = float(text.replace('B', '').strip())
                return int(number * 1000000000)
            except ValueError:
                return 0
        
        # Extract just numbers
        else:
            numbers = re.findall(r'\d+', text)
            if numbers:
                return int(numbers[0])
            return 0
    
    def extract_hashtags(self, text: str) -> List[str]:
        """Extract hashtags from text"""
        if not text:
            return []
        
        hashtags = re.findall(r'#(\w+)', text)
        return list(set(hashtags))
    
    def calculate_engagement_score(self, likes: int, comments: int, shares: int = 0, views: int = 0) -> float:
        """
        Calculate engagement score
        Formula: (likes + comments*2 + shares*3) / (views if views > 0 else 1)
        """
        engagement = likes + (comments * 2) + (shares * 3)
        
        if views > 0:
            return round((engagement / views) * 100, 2)
        else:
            return round(engagement, 2)
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters but keep hashtags and mentions
        text = text.strip()
        
        return text
    
    async def handle_popup(self):
        """Handle common popups (login prompts, cookies, etc.)"""
        try:
            # Try to close common popup selectors
            popup_selectors = [
                "button:has-text('Not Now')",
                "button:has-text('Accept')",
                "button:has-text('Close')",
                "button:has-text('Dismiss')",
                "[aria-label='Close']",
                ".modal-close",
                "[data-testid='close-button']"
            ]
            
            for selector in popup_selectors:
                try:
                    button = await self.page.query_selector(selector)
                    if button:
                        await button.click()
                        await asyncio.sleep(0.5)
                        logger.info(f"Closed popup with selector: {selector}")
                except:
                    continue
        except Exception as e:
            logger.debug(f"No popups to handle: {e}")
    
    @abstractmethod
    async def scrape_profile(self, username: str, num_posts: int = 10) -> List[Dict]:
        """
        Scrape posts from a user profile
        Must be implemented by each platform scraper
        """
        pass
    
    @abstractmethod
    async def scrape_hashtag(self, hashtag: str, num_posts: int = 10) -> List[Dict]:
        """
        Scrape posts from a hashtag
        Must be implemented by each platform scraper
        """
        pass
    
    async def scrape(self, target: str, content_type: str, num_posts: int = 10) -> List[Dict]:
        """
        Main scraping method that delegates to specific methods
        """
        try:
            await self.initialize()
            
            if content_type == "profile":
                posts = await self.scrape_profile(target, num_posts)
            elif content_type == "hashtag":
                posts = await self.scrape_hashtag(target, num_posts)
            else:
                raise ValueError(f"Invalid content type: {content_type}")
            
            logger.info(f"Scraped {len(posts)} posts from {self.platform}")
            return posts
        
        except Exception as e:
            logger.error(f"Error scraping {self.platform}: {e}")
            raise
        
        finally:
            await self.close()
