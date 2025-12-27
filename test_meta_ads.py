#!/usr/bin/env python3
"""
Test script for Meta Ads Library automation
Demonstrates the complete workflow: search Meta Ads → extract URLs → fill forms → subscribe
"""
import asyncio
import logging
from pathlib import Path
import json
from datetime import datetime

from browser_manager import BrowserManager
from form_detector import FormDetector
from form_filler import FormFiller, SubscriberData, MetaAdsAutomationEngine
from meta_scraper import MetaAdsScraper
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger("newsletter_scraper")


async def main():
    """Main test function"""
    
    logger.info("=" * 80)
    logger.info("META ADS LIBRARY AUTOMATION TEST")
    logger.info("=" * 80)
    
    # Initialize components
    logger.info("\n[STEP 1] Initializing components...")
    browser = BrowserManager(headless=False, timeout=60000)
    form_detector = FormDetector()
    form_filler = FormFiller(browser, form_detector)
    
    # Create automation engine
    automation_engine = MetaAdsAutomationEngine(browser, form_detector, form_filler)
    
    logger.info("✓ All components initialized successfully\n")
    
    # Define test parameters
    search_query = "SaaS"  # Can also try: "newsletter", "subscription", "email", "signup"
    subscriber = SubscriberData(
        name="John Doe",
        email="inhotedits@gmail.com",
        company="Tech Corp",
        country="USA"
    )
    
    # Run full automation
    logger.info(f"[STEP 2] Starting Meta Ads automation...")
    logger.info(f"Search Query: {search_query}")
    logger.info(f"Subscriber: {subscriber.email}")
    logger.info(f"Max Ads to process: 5\n")
    
    try:
        result = await automation_engine.run_full_automation(
            search_query=search_query,
            subscriber_data=subscriber,
            country="ALL",
            max_ads=5,
            take_screenshots=False
        )
        
        # Save results
        logger.info("\n[STEP 3] Saving results...")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save main results
        results_file = f"meta_ads_results_{timestamp}.json"
        with open(results_file, 'w') as f:
            json.dump({
                'search_query': result.search_query,
                'timestamp': result.timestamp,
                'urls_extracted': result.urls_extracted,
                'subscriptions_attempted': result.subscriptions_attempted,
                'subscriptions_successful': result.subscriptions_successful,
                'subscriptions_failed': result.subscriptions_failed,
                'results': result.results
            }, f, indent=2)
        
        logger.info(f"✓ Results saved to {results_file}")
        
        # Print summary
        logger.info("\n" + "=" * 80)
        logger.info("AUTOMATION SUMMARY")
        logger.info("=" * 80)
        logger.info(f"Search Query: {result.search_query}")
        logger.info(f"URLs Extracted: {result.urls_extracted}")
        logger.info(f"Subscriptions Attempted: {result.subscriptions_attempted}")
        logger.info(f"Subscriptions Successful: {result.subscriptions_successful}")
        logger.info(f"Subscriptions Failed: {result.subscriptions_failed}")
        
        if result.subscriptions_attempted > 0:
            success_rate = (result.subscriptions_successful / result.subscriptions_attempted) * 100
            logger.info(f"Success Rate: {success_rate:.1f}%")
        
        logger.info("=" * 80)
        
        return 0
    
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        return 1
    
    finally:
        logger.info("\nClosing browser...")
        await browser.close()
        logger.info("✓ Browser closed")


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
