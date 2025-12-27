"""
Meta Ads Library Scraper
Searches for ads and extracts landing page URLs with robust extraction.
Handles Meta Ads Library dynamic content and multiple extraction strategies.
"""
import asyncio
import logging
import re
import json
from typing import List, Set
from playwright.async_api import Page
from browser_manager import BrowserManager
from config import Config

logger = logging.getLogger("newsletter_scraper")

class MetaAdsScraper:
    """Scrapes landing page URLs from Meta Ads Library"""
    
    def __init__(self, browser_manager: BrowserManager):
        self.browser = browser_manager
        self.base_url = "https://www.facebook.com/ads/library/"
    
    async def search_ads(self, query: str, country: str = "ALL", ad_type: str = "all", max_ads: int = 10) -> List[str]:
        """
        Search for ads and return landing page URLs.
        Uses multiple extraction strategies to handle Meta Ads Library variations.
        
        Args:
            query: Search term (business name or keyword)
            country: Country code (default ALL, can be comma-separated like "US,GB")
            ad_type: Ad type (default all)
            max_ads: Maximum number of ads to process
            
        Returns:
            List of unique landing page URLs
        """
        if not self.browser.page:
            await self.browser.initialize()
            
        # Handle multiple countries
        countries = country.split(",") if "," in country else [country]
        all_urls: Set[str] = set()
        
        for current_country in countries:
            current_country = current_country.strip()
            if not current_country:
                continue
                
            logger.info(f"Searching Meta Ads Library for: {query} in {current_country}")
            
            page = self.browser.page
            search_url = f"{self.base_url}?active_status=active&ad_type={ad_type}&country={current_country}&q={query}&sort_data[direction]=desc&sort_data[mode]=relevancy_monthly_grouped&media_type=all"
            
            try:
                # Use proper timeout from config (30 seconds)
                await page.goto(search_url, wait_until="networkidle", timeout=Config.TIMEOUT)
            except Exception as e:
                logger.error(f"Failed to load Meta Ads Library for {current_country}: {e}")
                continue
            
            # Handle cookie consent if it appears
            await self._handle_consent(page)
            
            # Wait for ads to load dynamically
            await asyncio.sleep(3)
            
            # Scroll to load more ads dynamically
            logger.info(f"Scrolling to load ads for {current_country}...")
            for scroll_iter in range(5): # Reduced scroll iterations per country to keep it fast
                await page.mouse.wheel(0, 3000)
                await asyncio.sleep(1.5)
            
            # Wait for final content to load
            await asyncio.sleep(2)
            
            # Try multiple extraction strategies
            logger.info(f"Extracting landing page URLs for {current_country}...")
            
            country_urls: Set[str] = set()
            
            # Strategy 0: NEW - Extract from network requests (captured URLs)
            country_urls.update(await self._extract_from_network_logs(page, max_ads))
            
            # Strategy 1: Extract from visible links in ad cards
            country_urls.update(await self._extract_from_links(page, max_ads))
            
            # Strategy 2: Extract from data attributes
            country_urls.update(await self._extract_from_data_attributes(page, max_ads))
            
            # Strategy 3: Extract from onclick handlers
            country_urls.update(await self._extract_from_onclick_handlers(page, max_ads))
            
            # Strategy 4: Look for "Open Campaign Ads"
            country_urls.update(await self._extract_from_ad_details(page, max_ads))
            
            # Filter out Facebook URLs and invalid URLs
            valid_country_urls = {url for url in country_urls if url and not self._is_invalid_url(url)}
            all_urls.update(valid_country_urls)
            
            logger.info(f"Extracted {len(valid_country_urls)} unique URLs from {current_country}")
            
            if len(all_urls) >= max_ads:
                break
        
        logger.info(f"Extracted {len(all_urls)} unique landing page URLs total across all countries")
        return list(all_urls)[:max_ads]
    
    async def _extract_from_network_logs(self, page: Page, max_ads: int) -> Set[str]:
        """Extract landing URLs from page text content (fallback from visible ads)"""
        urls: Set[str] = set()
        
        try:
            # Get all visible text and look for URLs
            content = await page.evaluate(r"""
                () => {
                    const urls = new Set();
                    const bodyText = document.body.innerText;
                    
                    // Extract URLs from visible text
                    const urlPattern = /https?:\/\/([^\s"'<>]+)/g;
                    let match;
                    while ((match = urlPattern.exec(bodyText)) !== null) {
                        let url = match[0];
                        // Clean URL
                        url = url.replace(/[,;:\]}\)"\s]+$/, '');
                        if (url.length > 15 && !url.includes('facebook.com')) {
                            urls.add(url);
                        }
                    }
                    
                    return Array.from(urls);
                }
            """)
            
            for url in content[:max_ads*2]:
                if url and not self._is_invalid_url(url):
                    urls.add(url)
                    logger.debug(f"Found URL from page content: {url}")
        
        except Exception as e:
            logger.debug(f"Error extracting from network logs: {e}")
        
        return urls
    
    
    async def _handle_consent(self, page: Page) -> None:
        """Handle cookie consent dialogs"""
        try:
            # Try multiple consent button selectors
            consent_selectors = [
                'button[data-cookiebanner="accept_button"]',
                'button:has-text("Allow all cookies")',
                'button:has-text("Accept all")',
                'button:has-text("Agree")',
            ]
            
            for selector in consent_selectors:
                try:
                    button = await page.query_selector(selector)
                    if button:
                        await button.click()
                        await asyncio.sleep(1)
                        logger.info("Consent accepted")
                        return
                except:
                    pass
        except:
            pass
    
    async def _extract_from_links(self, page: Page, max_ads: int) -> Set[str]:
        """Extract URLs from visible links in ad listings"""
        urls: Set[str] = set()
        
        try:
            # Get all links that might be landing pages
            links = await page.evaluate(r"""
                () => {
                    const urls = new Set();
                    
                    // Look for links in ad cards - be VERY aggressive
                    document.querySelectorAll('a[href]').forEach(link => {
                        let href = link.getAttribute('href');
                        
                        // Skip fragments and relative URLs
                        if (!href || href.startsWith('#') || href.startsWith('/ads')) {
                            return;
                        }
                        
                        // Handle URL-encoded and wrapped URLs
                        if (href.includes('utm_source') || href.includes('utm_medium')) {
                            // Extract actual URL from tracking parameters
                            try {
                                let url = href;
                                if (url.includes('/?u=')) {
                                    const match = url.match(/\/?u=([^&]+)/);
                                    if (match) url = decodeURIComponent(match[1]);
                                }
                                href = url;
                            } catch(e) {}
                        }
                        
                        // Decode URL-encoded links
                        if (href.includes('%')) {
                            try {
                                href = decodeURIComponent(href);
                            } catch(e) {}
                        }
                        
                        // Skip Meta social sites
                        if (href.includes('facebook.com') ||
                            href.includes('instagram.com') ||
                            href.includes('whatsapp.com') ||
                            href.includes('threads.net') ||
                            href.includes('l.facebook.com') ||
                            href.includes('lm.facebook.com') ||
                            href.includes('ads-reporting')) {
                            return;
                        }
                        
                        // Must be valid HTTP URL
                        if ((href.includes('http://') || href.includes('https://')) && href.length > 10) {
                            urls.add(href);
                        }
                    });
                    
                    return Array.from(urls);
                }
            """)
            
            for url in links[:max_ads*2]:
                if url and not self._is_invalid_url(url):
                    urls.add(url)
                    logger.debug(f"Found link: {url}")
        
        except Exception as e:
            logger.debug(f"Error extracting links: {e}")
        
        return urls
    
    async def _extract_from_data_attributes(self, page: Page, max_ads: int) -> Set[str]:
        """Extract URLs from data attributes (Meta stores URLs in attributes)"""
        urls: Set[str] = set()
        
        try:
            data_urls = await page.evaluate(r"""
                () => {
                    const urls = new Set();
                    
                    // AGGRESSIVE: Check ALL elements for URL patterns
                    document.querySelectorAll('*').forEach(el => {
                        // Check standard data attributes
                        const dataLink = el.getAttribute('data-link');
                        const dataUrl = el.getAttribute('data-url');
                        const dataHref = el.getAttribute('data-href');
                        
                        if (dataLink && dataLink.includes('http')) urls.add(dataLink);
                        if (dataUrl && dataUrl.includes('http')) urls.add(dataUrl);
                        if (dataHref && dataHref.includes('http')) urls.add(dataHref);
                        
                        // Check ALL attributes for URLs
                        for (let attr of el.attributes) {
                            const val = attr.value;
                            if (typeof val === 'string' && val.length > 10) {
                                // Match http(s):// URLs
                                const urlMatches = val.matchAll(/https?:\/\/[^\s"'<>]+/g);
                                for (let match of urlMatches) {
                                    let url = match[0];
                                    // Clean up URL endings
                                    url = url.replace(/[,;:\]}\)"\s]+$/, '');
                                    if (url.length > 10 && (url.startsWith('http://') || url.startsWith('https://'))) {
                                        urls.add(url);
                                    }
                                }
                            }
                        }
                    });
                    
                    return Array.from(urls);
                }
            """)
            
            for url in data_urls[:max_ads*2]:
                if url and not self._is_invalid_url(url):
                    urls.add(url)
                    logger.debug(f"Found data attribute URL: {url}")
        
        except Exception as e:
            logger.debug(f"Error extracting from data attributes: {e}")
        
        return urls
    
    async def _extract_from_onclick_handlers(self, page: Page, max_ads: int) -> Set[str]:
        """Extract URLs from onclick handlers and event attributes"""
        urls: Set[str] = set()
        
        try:
            onclick_urls = await page.evaluate(r"""
                () => {
                    const urls = new Set();
                    
                    // Meta uses onclick handlers
                    document.querySelectorAll('[onclick]').forEach(el => {
                        const onclick = el.getAttribute('onclick');
                        const urlMatch = onclick?.match(/https?:\/\/[^\s'"\\)]+/);
                        if (urlMatch) {
                            urls.add(urlMatch[0]);
                        }
                    });
                    
                    // Check all elements with data- prefixed attributes that might contain URLs
                    document.querySelectorAll('[data-*]').forEach(el => {
                        for (let attr of el.attributes) {
                            if (attr.name.startsWith('data-') && attr.value.includes('http')) {
                                const urlMatch = attr.value.match(/https?:\/\/[^\s'"]+/);
                                if (urlMatch) {
                                    urls.add(urlMatch[0]);
                                }
                            }
                        }
                    });
                    
                    return Array.from(urls);
                }
            """)
            
            for url in onclick_urls[:max_ads]:
                if url and not self._is_invalid_url(url):
                    urls.add(url)
                    logger.debug(f"Found onclick URL: {url}")
        
        except Exception as e:
            logger.debug(f"Error extracting from onclick: {e}")
        
        return urls
    
    async def _extract_from_ad_details(self, page: Page, max_ads: int) -> Set[str]:
        """Try clicking on ad cards to open their details and extract landing URLs"""
        urls: Set[str] = set()
        
        try:
            # Find clickable ad card elements - be VERY aggressive
            cards_info = await page.evaluate(r"""
                () => {
                    const cards = [];
                    
                    // Look for obvious ad containers
                    document.querySelectorAll('[role="listitem"], [role="article"], div[data-testid*="ad"], div[class*="ad"]').forEach(card => {
                        const html = card.outerHTML;
                        
                        // Extract all URLs from card HTML
                        const urlMatches = html.matchAll(/https?:\/\/[^\s"'<>{}]+/g);
                        for (let match of urlMatches) {
                            let url = match[0];
                            url = url.replace(/[,;:\]}\)"\s]+$/, '');
                            if (url.length > 10) {
                                cards.push({
                                    url: url,
                                    text: card.textContent.substring(0, 100)
                                });
                            }
                        }
                    });
                    
                    return cards;
                }
            """)
            
            for card in cards_info[:max_ads*2]:
                if card['url'] and not self._is_invalid_url(card['url']):
                    urls.add(card['url'])
                    logger.debug(f"Extracted from ad details: {card['url']}")
        
        except Exception as e:
            logger.debug(f"Error in ad details extraction: {e}")
        
        return urls
    
    def _is_invalid_url(self, url: str) -> bool:
        """Check if URL is valid and not from Facebook/Instagram"""
        if not url:
            return True
        
        # Clean up the URL first
        url = url.strip()
        if not url:
            return True
        
        invalid_patterns = [
            'facebook.com',
            'instagram.com',
            'whatsapp.com',
            'threads.net',
            'l.facebook.com',
            'lm.facebook.com',
            'reels',
            'watch',
            'youtube.com',
            'data:',
            '#',
            'javascript:',
            'ads-reporting',
            'ads-library',
            'fbcdn.net',  # Facebook CDN
            'static.xx.fbcdn.net',  # Facebook static assets
            'scontent.',  # Facebook content CDN
            'video.',  # Video CDN
            '.mp4',  # Video files
            '.js',  # JavaScript files
            '.css',  # CSS files
            '.png',  # Image files
            '.jpg',  # Image files
            '.gif',  # Image files
            '.svg',  # SVG files
            'rsrc.php',  # Facebook resources
            '.woff',  # Font files
            '.ttf',  # Font files
        ]
        
        url_lower = url.lower()
        
        # Must start with http
        if not (url_lower.startswith('http://') or url_lower.startswith('https://')):
            return True
        
        # Check invalid patterns
        if any(pattern in url_lower for pattern in invalid_patterns):
            return True
        
        # Must have a proper domain (at least 2 dots for TLD)
        if url.count('.') < 1:
            return True
        
        # Must not be too short (likely not a real URL)
        if len(url) < 20:
            return True
        
        # Should not be mostly query parameters
        if url.count('&') > 10:
            return True
        
        return False
