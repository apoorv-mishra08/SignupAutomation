#!/bin/bash
# Meta Ads Automation - Start Guide
# Copy-paste ready commands to get started

# =============================================================================
# STEP 1: Verify Installation
# =============================================================================

echo "Checking Python version..."
python --version  # Should be 3.9+

echo "Checking required packages..."
python -c "import playwright, openai, dotenv; print('✓ All packages installed')"

echo "Compiling Python files..."
python -m py_compile form_filler.py gui.py test_automation.py quickstart.py
echo "✓ No syntax errors found"

# =============================================================================
# STEP 2: Set API Key (Required)
# =============================================================================

# Option A: Set environment variable (Linux/Mac)
export OPENAI_API_KEY="sk-..."

# Option B: Add to .env file (All platforms)
# Create .env file with:
# OPENAI_API_KEY=sk-...
# OPENAI_MODEL=gpt-4o
# CAPTCHA_API_KEY=...  (optional)

# =============================================================================
# STEP 3: Verify Browser Setup
# =============================================================================

echo "Installing Playwright browsers..."
playwright install chromium

echo "Testing browser..."
python test_automation.py

# =============================================================================
# STEP 4: Launch & Use
# =============================================================================

# Option A: Use Interactive Menu (Recommended)
python quickstart.py
# Then select:
# 1. Launch GUI
# 2. Run Test
# 3. Check Configuration
# 4. View Documentation
# 5. Exit

# Option B: Launch GUI Directly
python gui.py
# Then:
# - Enter your API keys
# - Set search query (e.g., "SaaS Newsletter")
# - Enter subscriber details
# - Click "START AUTOMATION"

# Option C: Run Test Script
python test_automation.py
# Shows complete workflow with predefined parameters

# =============================================================================
# AUTOMATION WORKFLOW
# =============================================================================

# The system will:
# 1. Search Meta Ads Library for ads matching your query
# 2. Extract landing page URLs from the ads
# 3. Visit each landing page
# 4. Detect form fields using AI
# 5. Fill detected fields with your subscriber info
# 6. Submit the forms
# 7. Verify submissions succeeded
# 8. Export detailed JSON results

# =============================================================================
# QUICK REFERENCE
# =============================================================================

# Check configuration
python quickstart.py
# Select option 3

# Run a quick test
python test_automation.py

# View documentation
python quickstart.py
# Select option 4

# Monitor progress
# - Watch GUI progress bar
# - Check execution log
# - See task status in real-time

# Get results
# - JSON file in output directory
# - Success/failure for each URL
# - Per-URL error messages
# - Success rate percentage

# =============================================================================
# ENVIRONMENT VARIABLES
# =============================================================================

# Required
OPENAI_API_KEY=sk-...                    # Your OpenAI API key

# Optional but recommended
OPENAI_MODEL=gpt-4o                      # Default GPT model
CAPTCHA_API_KEY=...                      # For CAPTCHA solving
SEARCH_QUERY="SaaS Newsletter"            # Default search term
MAX_ADS=5                                 # Max ads to process
HEADLESS=false                            # Show browser (true=hidden)

# =============================================================================
# TROUBLESHOOTING
# =============================================================================

# Problem: API key not found
# Solution:
export OPENAI_API_KEY="sk-..."
# Or add to .env file

# Problem: Browser won't launch
# Solution:
playwright install chromium

# Problem: No forms detected
# Solution:
# 1. Enable screenshots in GUI
# 2. Check form exists on page
# 3. Try different search query

# Problem: Forms won't submit
# Solution:
# 1. Check submit button exists
# 2. Look for JavaScript validation
# 3. Try enabling screenshots

# =============================================================================
# NEXT STEPS
# =============================================================================

echo "✅ Setup Complete!"
echo ""
echo "Next steps:"
echo "1. Set your OPENAI_API_KEY"
echo "2. Run: python quickstart.py"
echo "3. Select option 1 (Launch GUI)"
echo "4. Configure your search and subscriber details"
echo "5. Click START AUTOMATION"
echo ""
echo "Or run test immediately:"
echo "   python test_automation.py"
echo ""
echo "For documentation, see:"
echo "   - META_ADS_AUTOMATION_GUIDE.md"
echo "   - QUICK_REFERENCE.md"
echo "   - IMPLEMENTATION_SUMMARY.md"

# =============================================================================
# COMMANDS FOR DIFFERENT USE CASES
# =============================================================================

# Use Case 1: Quick GUI test
python gui.py

# Use Case 2: Verify everything works
python test_automation.py

# Use Case 3: Check configuration
python -c "from config import Config; Config.validate()"

# Use Case 4: Interactive menu
python quickstart.py

# Use Case 5: Advanced - Custom Python script
cat > my_automation.py << 'EOF'
import asyncio
from form_filler import MetaAdsAutomationEngine, FormFiller
from form_detector import FormDetector
from browser_manager import BrowserManager
from form_filler import SubscriberData

async def main():
    browser = BrowserManager()
    await browser.initialize()
    
    detector = FormDetector()
    filler = FormFiller(browser, detector)
    engine = MetaAdsAutomationEngine(browser, detector, filler)
    
    subscriber = SubscriberData(
        name="Your Name",
        email="your@email.com",
        company="Your Company"
    )
    
    result = await engine.run_full_automation(
        search_query="Your Search",
        subscriber_data=subscriber,
        max_ads=5
    )
    
    print(f"Success Rate: {result.subscriptions_successful}/{result.subscriptions_attempted}")
    await browser.close()

asyncio.run(main())
EOF

python my_automation.py

# =============================================================================
# FILE LOCATIONS
# =============================================================================

# Source code:
# - form_filler.py      : Form filling + automation engine
# - gui.py              : Graphical user interface
# - test_automation.py  : Test script
# - quickstart.py       : Interactive menu

# Documentation:
# - META_ADS_AUTOMATION_GUIDE.md   : Complete guide
# - QUICK_REFERENCE.md              : Cheat sheet
# - IMPLEMENTATION_SUMMARY.md        : Architecture

# Configuration:
# - .env                : Environment variables

# Results:
# - results/            : Output directory for JSON exports
# - screenshots/        : Form screenshots (if enabled)

# =============================================================================
# SUCCESS INDICATORS
# =============================================================================

# You'll know it's working when you see:
✓ "Meta Ads Automation - Test Run" in output
✓ "[STEP 1] Configuration Check" passes
✓ "[STEP 2] Initializing Browser" succeeds
✓ "[STEP 3] Initializing Form Detection & Filling" works
✓ "[STEP 6] Running Meta Ads Automation" starts
✓ URLs are extracted from Meta Ads Library
✓ Forms are detected on landing pages
✓ Forms are filled and submitted
✓ Results are exported to JSON

# =============================================================================

echo "✨ Ready to go! Start with: python quickstart.py"
