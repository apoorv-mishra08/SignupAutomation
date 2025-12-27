"""
Full System Test - Subscribe to real newsletters
"""
import asyncio
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from integrated_system import IntegratedNewsletterSystem
from form_filler import SubscriberData


async def run_full_test():
    """Run a complete test with real newsletter pages"""
    
    print("=" * 70)
    print("FULL SYSTEM TEST - NEWSLETTER SUBSCRIPTION AUTOMATION")
    print("=" * 70)
    
    # Load URLs from file
    urls_file = os.path.join(os.path.dirname(__file__), "data", "urls.json")
    with open(urls_file, 'r') as f:
        urls = json.load(f)
    
    print(f"\nURLs to process: {len(urls)}")
    for url in urls:
        print(f"  - {url}")
    
    # Create test subscriber data
    subscriber = SubscriberData(
        email="test.automation.2024@gmail.com",
        name="Test Subscriber",
        phone="+1555123456",
        company="Test Automation Inc"
    )
    
    print(f"\nSubscriber email: {subscriber.email}")
    print(f"Subscriber name: {subscriber.name}")
    
    # Initialize the system
    system = IntegratedNewsletterSystem()
    
    try:
        await system.initialize()
        
        # Process each URL
        results = await system.subscribe_batch(
            urls=urls,
            subscriber=subscriber,
            delay_between=3.0
        )
        
        # Print summary
        print("\n" + "=" * 70)
        print("TEST RESULTS SUMMARY")
        print("=" * 70)
        
        successful = 0
        failed = 0
        
        for result in results:
            if result.success:
                successful += 1
                status = "✅ SUCCESS"
            else:
                failed += 1
                status = "❌ FAILED"
            
            print(f"\n{status}: {result.url}")
            print(f"   Fields detected: {result.form_fields_detected}")
            print(f"   CAPTCHA solved: {result.captcha_solved}")
            if result.error:
                print(f"   Error: {result.error}")
            if result.screenshot_path:
                print(f"   Screenshot: {result.screenshot_path}")
        
        print(f"\n{'=' * 70}")
        print(f"TOTAL: {successful} successful, {failed} failed out of {len(results)}")
        print(f"{'=' * 70}")
        
    finally:
        await system.close()
        print("\nTest complete!")


if __name__ == "__main__":
    asyncio.run(run_full_test())
