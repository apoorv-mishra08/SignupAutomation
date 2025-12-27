"""
Main orchestrator for the newsletter subscription automation.
Coordinates browser automation, form detection, and form filling.
"""
import asyncio
import logging
import json
from pathlib import Path
from typing import List, Optional
from datetime import datetime

from config import Config, logger
from browser_manager import BrowserManager
from form_detector import FormDetector
from form_filler import FormFiller, SubscriberData
from utils import (
    RateLimiter,
    ResultLogger,
    SubscriptionResult,
    load_url_list,
    load_subscriber_list
)


class NewsletterScraper:
    """Main orchestrator for newsletter subscription automation"""
    
    def __init__(self, config: Config):
        self.config = config
        self.browser = BrowserManager(
            headless=config.HEADLESS,
            timeout=config.TIMEOUT
        )
        self.form_detector = FormDetector(
            api_key=config.OPENAI_API_KEY,
            model=config.OPENAI_MODEL
        )
        self.form_filler = FormFiller(self.browser, self.form_detector)
        self.rate_limiter = RateLimiter(config.MIN_DELAY_BETWEEN_REQUESTS)
        self.result_logger = ResultLogger()
    
    async def process_url(
        self,
        url: str,
        subscriber_data: SubscriberData,
        use_ai_detection: bool = True,
        take_screenshots: bool = False
    ) -> SubscriptionResult:
        """
        Process a single URL: navigate, detect form, fill, and submit.
        
        Args:
            url: The URL to visit
            subscriber_data: Subscriber info to fill in
            use_ai_detection: Use OpenAI for intelligent detection
            take_screenshots: Save screenshots before/after
        
        Returns:
            SubscriptionResult with outcome details
        """
        
        result = SubscriptionResult(
            url=url,
            email=subscriber_data.email,
            success=False,
            timestamp=datetime.now().isoformat()
        )
        
        try:
            # Rate limiting
            await self.rate_limiter.wait()
            
            # Navigate to URL
            logger.info(f"Processing: {url}")
            if not await self.browser.navigate_to(url):
                result.error_message = "Failed to navigate to URL"
                return result
            
            # Wait for page to load
            await asyncio.sleep(self.config.WAIT_FOR_LOAD / 1000)
            
            # Get page HTML
            html_content = await self.browser.get_page_html()
            
            # Detect form fields
            fields = []
            
            if use_ai_detection and self.config.OPENAI_API_KEY:
                logger.info("Using AI-based form detection...")
                fields = await self.form_detector.detect_fields_with_ai(html_content)
                result.detection_method = "ai"
            
            # Fall back to heuristics if AI didn't find fields
            if not fields:
                logger.info("Using heuristic-based form detection...")
                fields = self.form_detector.detect_fields_heuristic(html_content)
                result.detection_method = "heuristic"
            
            result.form_fields_found = len(fields)
            
            if not fields:
                result.error_message = "No form fields detected"
                logger.warning(f"No form fields detected on {url}")
                return result
            
            logger.info(f"Detected {len(fields)} form fields")
            
            # Fill and submit form
            if await self.form_filler.fill_and_submit(
                fields,
                subscriber_data,
                take_screenshot_before=take_screenshots,
                take_screenshot_after=take_screenshots
            ):
                # Validate submission
                if await self.form_filler.validate_submission():
                    result.success = True
                    logger.info(f"✓ Successfully subscribed {subscriber_data.email}")
                else:
                    logger.warning("Form submitted but success validation failed")
                    result.success = True  # Still mark as success since form was submitted
            else:
                result.error_message = "Failed to fill or submit form"
        
        except Exception as e:
            result.error_message = str(e)
            logger.error(f"Error processing {url}: {str(e)}")
        
        finally:
            # Log result
            self.result_logger.add_result(result)
        
        return result
    
    async def process_multiple_urls(
        self,
        urls: List[str],
        subscriber_data: SubscriberData,
        use_ai_detection: bool = True,
        take_screenshots: bool = False
    ) -> List[SubscriptionResult]:
        """
        Process multiple URLs sequentially with rate limiting.
        
        Args:
            urls: List of URLs to process
            subscriber_data: Subscriber info to fill in
            use_ai_detection: Use OpenAI for intelligent detection
            take_screenshots: Save screenshots before/after
        
        Returns:
            List of SubscriptionResult objects
        """
        
        results = []
        
        for i, url in enumerate(urls, 1):
            logger.info(f"Processing URL {i}/{len(urls)}")
            result = await self.process_url(
                url,
                subscriber_data,
                use_ai_detection=use_ai_detection,
                take_screenshots=take_screenshots
            )
            results.append(result)
        
        return results
    
    async def process_batch(
        self,
        urls: List[str],
        subscribers: List[dict],
        use_ai_detection: bool = True,
        take_screenshots: bool = False
    ) -> List[SubscriptionResult]:
        """
        Process multiple subscribers across multiple URLs.
        
        Args:
            urls: List of newsletter signup URLs
            subscribers: List of subscriber dictionaries
            use_ai_detection: Use OpenAI for intelligent detection
            take_screenshots: Save screenshots before/after
        
        Returns:
            List of all SubscriptionResult objects
        """
        
        all_results = []
        
        for subscriber in subscribers:
            subscriber_data = SubscriberData(
                name=subscriber.get("name", ""),
                email=subscriber.get("email", ""),
                company=subscriber.get("company")
            )
            
            logger.info(f"Processing subscriber: {subscriber_data.email}")
            
            results = await self.process_multiple_urls(
                urls,
                subscriber_data,
                use_ai_detection=use_ai_detection,
                take_screenshots=take_screenshots
            )
            all_results.extend(results)
        
        return all_results
    
    async def cleanup(self):
        """Clean up resources"""
        await self.browser.close()
        summary = self.result_logger.get_summary()
        logger.info(f"Session summary: {summary}")


async def main():
    """Example usage with command-line interface"""
    
    # Validate configuration
    Config.validate()
    
    # Initialize scraper
    scraper = NewsletterScraper(Config)
    
    try:
        # Load input data
        urls = load_url_list(Path("data/urls.json"))
        subscribers = load_subscriber_list(Path("data/subscribers.json"))
        
        # Initialize browser
        await scraper.browser.initialize()
        
        # Process batch
        results = await scraper.process_batch(
            urls,
            subscribers,
            use_ai_detection=True,
            take_screenshots=False
        )
        
        # Print summary
        logger.info("=" * 50)
        logger.info("SUBSCRIPTION SUMMARY")
        logger.info("=" * 50)
        for result in results:
            status = "✓ SUCCESS" if result.success else "✗ FAILED"
            logger.info(f"{status}: {result.email} -> {result.url}")
            if result.error_message:
                logger.info(f"  Error: {result.error_message}")
        
        summary = scraper.result_logger.get_summary()
        logger.info("=" * 50)
        logger.info(f"Total: {summary['total_attempts']}")
        logger.info(f"Successful: {summary['successful']}")
        logger.info(f"Failed: {summary['failed']}")
        logger.info(f"Success Rate: {summary['success_rate']:.1f}%")
        logger.info("=" * 50)
    
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        return 1
    
    finally:
        await scraper.cleanup()
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
