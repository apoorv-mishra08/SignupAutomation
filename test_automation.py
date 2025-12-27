"""
Meta Ads Automation - Quick Test Script
Demonstrates the complete automation workflow
"""
import asyncio
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from browser_manager import BrowserManager
from form_detector import FormDetector
from form_filler import FormFiller, SubscriberData, MetaAdsAutomationEngine
from config import Config, setup_logging

setup_logging()
import logging
logger = logging.getLogger("newsletter_scraper")


async def test_automation():
    """Test the complete Meta Ads automation workflow"""
    
    print("\n" + "=" * 80)
    print("META ADS AUTOMATION - TEST RUN")
    print("=" * 80)
    
    # Configuration check
    print("\n[STEP 1] Configuration Check")
    print(f"  OpenAI API Key: {'✓ Configured' if Config.OPENAI_API_KEY else '✗ Missing'}")
    print(f"  OpenAI Model: {Config.OPENAI_MODEL}")
    print(f"  Headless Mode: {Config.HEADLESS}")
    
    # Initialize browser
    print("\n[STEP 2] Initializing Browser")
    browser = BrowserManager(headless=False, timeout=60000)  # 60 second timeout
    await browser.initialize()
    print("  ✓ Browser initialized")
    
    # Initialize form detection and filling
    print("\n[STEP 3] Initializing Form Detection & Filling")
    detector = FormDetector(
        api_key=Config.OPENAI_API_KEY,
        model=Config.OPENAI_MODEL
    )
    filler = FormFiller(browser, detector)
    print("  ✓ Form detection and filling initialized")
    
    # Initialize automation engine
    print("\n[STEP 4] Initializing Meta Ads Automation Engine")
    engine = MetaAdsAutomationEngine(browser, detector, filler)
    print("  ✓ Automation engine ready")
    
    # Create subscriber data
    print("\n[STEP 5] Creating Subscriber Data")
    subscriber = SubscriberData(
        name="Test User",
        email="test@example.com",
        company="Test Company",
        phone="+1234567890"
    )
    print(f"  Name: {subscriber.name}")
    print(f"  Email: {subscriber.email}")
    print(f"  Company: {subscriber.company}")
    
    try:
        # Run automation
        print("\n[STEP 6] Running Meta Ads Automation")
        print("  Searching for: 'SaaS Newsletter' (Max 5 ads)")
        print("  This may take a few minutes...\n")
        
        result = await engine.run_full_automation(
            search_query="SaaS Newsletter",
            subscriber_data=subscriber,
            country="ALL",
            max_ads=5,
            take_screenshots=False
        )
        
        # Display results
        print("\n" + "=" * 80)
        print("AUTOMATION RESULTS")
        print("=" * 80)
        print(f"Search Query:          {result.search_query}")
        print(f"URLs Extracted:        {result.urls_extracted}")
        print(f"Subscriptions Attempted: {result.subscriptions_attempted}")
        print(f"Subscriptions Successful: {result.subscriptions_successful}")
        print(f"Subscriptions Failed:    {result.subscriptions_failed}")
        
        if result.subscriptions_attempted > 0:
            success_rate = (result.subscriptions_successful / result.subscriptions_attempted) * 100
            print(f"Success Rate:          {success_rate:.1f}%")
        
        # Show detailed results
        if result.results:
            print("\nDetailed Results:")
            for i, sub_result in enumerate(result.results, 1):
                status = "✓ SUCCESS" if sub_result['success'] else "✗ FAILED"
                print(f"\n  {i}. {status}")
                print(f"     URL: {sub_result['url'][:60]}...")
                if sub_result.get('error'):
                    print(f"     Error: {sub_result['error']}")
        
        # Export results
        print("\n" + "=" * 80)
        print("EXPORTING RESULTS")
        print("=" * 80)
        
        output_dir = "results"
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = os.path.join(output_dir, f"test_results_{timestamp}.json")
        
        engine.export_results(result_file)
        print(f"✓ Results exported to: {result_file}")
        
    except Exception as e:
        print(f"\n✗ Error: {str(e)}")
        logger.error(f"Automation failed: {str(e)}", exc_info=True)
    
    finally:
        # Cleanup
        print("\n[CLEANUP] Closing browser...")
        await browser.close()
        print("✓ Browser closed")
        
        print("\n" + "=" * 80)
        print("TEST COMPLETE")
        print("=" * 80)
        print("\nNext steps:")
        print("  1. Review the exported results JSON")
        print("  2. Launch GUI for full automation: python gui.py")
        print("  3. Configure your API keys and preferences")
        print("  4. Run production automation")


if __name__ == "__main__":
    asyncio.run(test_automation())
