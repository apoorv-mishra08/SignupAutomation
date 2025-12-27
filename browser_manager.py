"""
Browser management using Playwright.
Handles browser lifecycle, page management, and resource cleanup.
"""
import asyncio
import logging
from typing import Optional
from playwright.async_api import async_playwright, Browser, Page, BrowserContext

logger = logging.getLogger("newsletter_scraper")


class BrowserManager:
    """Manages Playwright browser instances"""
    
    def __init__(self, headless: bool = True, timeout: int = 30000):
        self.headless = headless
        self.timeout = timeout
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.playwright = None
    
    async def initialize(self) -> Page:
        """Initialize browser and return a page"""
        try:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(headless=self.headless)
            self.context = await self.browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            self.page = await self.context.new_page()
            self.page.set_default_timeout(self.timeout)
            
            logger.info(f"Browser initialized (headless={self.headless})")
            return self.page
        except Exception as e:
            logger.error(f"Failed to initialize browser: {str(e)}")
            raise
    
    async def navigate_to(self, url: str, wait_until: str = "load") -> bool:
        """Navigate to a URL with error handling"""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        
        try:
            await self.page.goto(url, wait_until=wait_until, timeout=self.timeout)
            logger.info(f"Successfully navigated to {url}")
            return True
        except Exception as e:
            logger.error(f"Failed to navigate to {url}: {str(e)}")
            return False
    
    async def get_page_html(self) -> str:
        """Get current page HTML"""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        return await self.page.content()
    
    async def take_screenshot(self, filepath: str) -> bool:
        """Take screenshot of current page"""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        try:
            await self.page.screenshot(path=filepath)
            logger.info(f"Screenshot saved to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Failed to take screenshot: {str(e)}")
            return False
    
    async def fill_input(self, selector: str, value: str, timeout: int = 5000) -> bool:
        """Fill an input field with error handling"""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        
        try:
            await self.page.fill(selector, value, timeout=timeout)
            logger.debug(f"Filled input {selector} with value")
            return True
        except Exception as e:
            logger.warning(f"Failed to fill input {selector}: {str(e)}")
            return False
    
    async def click_element(self, selector: str, timeout: int = 5000) -> bool:
        """Click an element with error handling"""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        
        try:
            await self.page.click(selector, timeout=timeout)
            logger.debug(f"Clicked element {selector}")
            return True
        except Exception as e:
            logger.warning(f"Failed to click element {selector}: {str(e)}")
            return False
    
    async def wait_for_selector(self, selector: str, timeout: int = 5000) -> bool:
        """Wait for element to appear"""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        
        try:
            await self.page.wait_for_selector(selector, timeout=timeout)
            return True
        except Exception as e:
            logger.debug(f"Element {selector} did not appear: {str(e)}")
            return False
    
    async def evaluate_js(self, script: str):
        """Execute JavaScript in page context"""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        return await self.page.evaluate(script)
    
    async def close(self):
        """Close browser and clean up resources"""
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            logger.info("Browser closed successfully")
        except Exception as e:
            logger.error(f"Error closing browser: {str(e)}")
