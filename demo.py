"""
Quick Demo - Test the system with a sample form
"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from browser_manager import BrowserManager
from config import Config, setup_logging
import logging

setup_logging()
logger = logging.getLogger("newsletter_scraper")


async def demo():
    """Run a quick demo of the browser automation"""
    
    print("=" * 60)
    print("NEWSLETTER SUBSCRIPTION SYSTEM - DEMO")
    print("=" * 60)
    
    # Check configuration (Config uses class attributes)
    print("\nConfiguration Check:")
    print(f"  OpenAI API Key: {'✓ Configured' if Config.OPENAI_API_KEY else '✗ Missing'}")
    print(f"  OpenAI Model: {Config.OPENAI_MODEL}")
    print(f"  2Captcha Key: {'✓ Configured' if os.getenv('CAPTCHA_API_KEY') else '✗ Not configured'}")
    print(f"  Headless Mode: {Config.HEADLESS}")
    
    print("\nStarting browser...")
    browser = BrowserManager(headless=False)  # Show browser for demo
    
    try:
        await browser.initialize()
        print("✓ Browser launched successfully")
        
        # Navigate to a test page
        test_url = "https://www.google.com"
        print(f"\nNavigating to: {test_url}")
        await browser.navigate_to(test_url)
        print("✓ Navigation successful")
        
        # Take a screenshot
        screenshot_dir = os.path.join(os.path.dirname(__file__), "screenshots")
        os.makedirs(screenshot_dir, exist_ok=True)
        screenshot_path = os.path.join(screenshot_dir, "demo_screenshot.png")
        await browser.take_screenshot(screenshot_path)
        print(f"✓ Screenshot saved: {screenshot_path}")
        
        # Wait a moment to see the browser
        print("\nBrowser will close in 5 seconds...")
        await asyncio.sleep(5)
        
        print("\n" + "=" * 60)
        print("DEMO COMPLETE - System is working!")
        print("=" * 60)
        print("\nNext steps:")
        print("  1. Add real newsletter URLs to data/urls.json")
        print("  2. Run: python cli.py batch --urls-file data/urls.json")
        print("  3. Or use: python integrated_system.py")
        
    finally:
        await browser.close()


if __name__ == "__main__":
    asyncio.run(demo())
