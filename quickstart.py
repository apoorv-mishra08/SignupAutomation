#!/usr/bin/env python
"""
Meta Ads Automation - Quick Start
Complete setup and verification for automated form filling
"""
import os
import sys
import subprocess


def check_requirements():
    """Check if required packages are installed"""
    print("Checking requirements...")
    
    try:
        import tkinter
    except ImportError:
        print("✗ tkinter not found (required for GUI)")
        return False
    
    try:
        import asyncio
        import playwright
        import dotenv
    except ImportError as e:
        print(f"✗ Missing package: {e}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("✓ All requirements met")
    return True


def show_menu():
    """Show main menu options"""
    print("\n" + "=" * 60)
    print("META ADS AUTOMATION - QUICK START")
    print("=" * 60)
    print("\nSelect an option:")
    print("  1. Launch GUI (Full Automation)")
    print("  2. Run Test (Quick Verification)")
    print("  3. Check Configuration")
    print("  4. View Documentation")
    print("  5. Exit")
    print("\nEnter choice (1-5): ", end="")
    
    return input().strip()


def launch_gui():
    """Launch the GUI"""
    print("\n" + "=" * 60)
    print("Launching Meta Ads Automation GUI...")
    print("=" * 60)
    print("\nGUI Features:")
    print("  • Search Meta Ads Library")
    print("  • Extract landing pages")
    print("  • Fill and submit forms automatically")
    print("  • Track progress in real-time")
    print("  • Export detailed results\n")
    
    try:
        subprocess.run([sys.executable, "gui.py"], cwd=os.path.dirname(__file__))
    except Exception as e:
        print(f"✗ Failed to launch GUI: {e}")


def run_test():
    """Run test automation"""
    print("\n" + "=" * 60)
    print("Running Meta Ads Automation Test...")
    print("=" * 60)
    print("\nTest Configuration:")
    print("  • Search Query: 'SaaS Newsletter'")
    print("  • Max Ads: 5")
    print("  • Headless Mode: Off (browser visible)")
    print("  • Screenshots: Disabled")
    print("\nThis will:")
    print("  1. Search Meta Ads Library")
    print("  2. Extract landing page URLs")
    print("  3. Detect forms on each page")
    print("  4. Fill and submit forms")
    print("  5. Export results to JSON\n")
    
    try:
        subprocess.run([sys.executable, "test_automation.py"], cwd=os.path.dirname(__file__))
    except Exception as e:
        print(f"✗ Failed to run test: {e}")


def check_config():
    """Check configuration"""
    print("\n" + "=" * 60)
    print("Configuration Check")
    print("=" * 60)
    
    from pathlib import Path
    from dotenv import load_dotenv
    
    # Load env
    env_file = Path(".env")
    if env_file.exists():
        load_dotenv()
        print("\n.env File: ✓ Found")
    else:
        print("\n.env File: ✗ Not found (will be created on first run)")
    
    # Check environment variables
    print("\nEnvironment Variables:")
    
    openai_key = os.getenv("OPENAI_API_KEY", "")
    print(f"  OPENAI_API_KEY: {'✓ Set' if openai_key else '✗ Not set'}")
    
    openai_model = os.getenv("OPENAI_MODEL", "gpt-4o")
    print(f"  OPENAI_MODEL: {openai_model}")
    
    captcha_key = os.getenv("CAPTCHA_API_KEY", "")
    print(f"  CAPTCHA_API_KEY: {'✓ Set' if captcha_key else '⚠ Not set (optional)'}")
    
    search_query = os.getenv("SEARCH_QUERY", "SaaS Marketing")
    print(f"  SEARCH_QUERY: {search_query}")
    
    max_ads = os.getenv("MAX_ADS", "5")
    print(f"  MAX_ADS: {max_ads}")
    
    headless = os.getenv("HEADLESS", "false")
    print(f"  HEADLESS: {headless}")
    
    print("\nRequired API Keys:")
    print("  OpenAI: https://platform.openai.com/api-keys")
    print("  2Captcha: https://2captcha.com/api")
    
    if not openai_key:
        print("\n⚠ Important: Set your OPENAI_API_KEY before running automation!")
        print("  Add to .env file or set as environment variable")


def show_docs():
    """Show documentation"""
    print("\n" + "=" * 60)
    print("Meta Ads Automation Documentation")
    print("=" * 60)
    
    docs = """
QUICK START GUIDE
=================

1. Configuration
   - Set OPENAI_API_KEY environment variable
   - Optionally set CAPTCHA_API_KEY for CAPTCHA handling
   - Configure search terms and preferences

2. Run Automation
   
   Option A: GUI (Recommended)
   $ python gui.py
   
   Option B: Test/Debug
   $ python test_automation.py
   
   Option C: Programmatic
   $ python your_script.py (see examples below)

3. How It Works
   
   Step 1: Search Meta Ads Library
           → Finds ads matching your search query
   
   Step 2: Extract Landing Pages
           → Gets URLs from ad CTAs
   
   Step 3: Detect Forms
           → Uses AI to find form fields
   
   Step 4: Fill Forms
           → Matches fields with subscriber data
   
   Step 5: Submit & Validate
           → Clicks submit button
           → Verifies submission occurred

4. Results
   
   - JSON export with detailed results
   - Per-URL success/failure status
   - Form field count and detection method
   - Error messages for debugging

KEY FEATURES
============

✓ Meta Ads Library Integration
  - Automatic ad discovery
  - Landing page URL extraction
  - Configurable search parameters

✓ Smart Form Detection
  - AI-powered field detection (GPT-4)
  - Heuristic fallback
  - Multi-language support

✓ Intelligent Form Filling
  - Auto dropdown matching
  - Popup detection & closure
  - Form validation

✓ Robust Submission Handling
  - Submission verification
  - Success indicator detection
  - Error recovery

✓ Comprehensive Reporting
  - JSON export
  - Real-time progress tracking
  - Detailed error logging

COMMON TASKS
============

Search for specific ads:
  search_query = "B2B SaaS Newsletter"
  max_ads = 10

Add subscriber details:
  name = "John Doe"
  email = "john@example.com"
  company = "Your Company"

Enable screenshots:
  take_screenshots = True

Run in headless mode:
  headless = True

Skip previously processed URLs:
  skip_urls = ["url1.com", "url2.com"]

TROUBLESHOOTING
===============

Problem: "No form fields detected"
Solution: Check if form uses JavaScript
         Enable screenshots to debug
         Try heuristic detection

Problem: "Form submission failed"
Solution: Page may require CAPTCHA
         Try with manual intervention
         Check for JavaScript validation

Problem: "API key errors"
Solution: Verify OpenAI API key validity
         Check API quota/balance
         Test with test_automation.py

DOCUMENTATION FILES
===================

META_ADS_AUTOMATION_GUIDE.md  - Complete integration guide
test_automation.py             - Test script with examples
gui.py                         - Full GUI with tracking
form_filler.py                 - Form filling engine
form_detector.py               - AI form detection
meta_scraper.py                - Meta Ads search

For more information, see META_ADS_AUTOMATION_GUIDE.md
"""
    
    print(docs)


def main():
    """Main menu loop"""
    
    # Check requirements first
    if not check_requirements():
        print("\n✗ Installation incomplete")
        print("Run: pip install -r requirements.txt")
        return 1
    
    while True:
        choice = show_menu()
        
        if choice == "1":
            launch_gui()
        elif choice == "2":
            run_test()
        elif choice == "3":
            check_config()
        elif choice == "4":
            show_docs()
        elif choice == "5":
            print("\nGoodbye!")
            return 0
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    sys.exit(main())
