"""
Quick Start Guide for the Newsletter Subscription System with Meta Ads Scraping
"""

# ============================================================================
# GETTING STARTED
# ============================================================================

## Prerequisites
- Python 3.12+
- pip (Python package manager)
- API Keys:
  - OpenAI API Key (for GPT-4o form detection)
  - 2captcha API Key (for CAPTCHA solving - optional)

## Installation

1. Install required packages:
   pip install -r requirements.txt

2. Copy environment template:
   cp .env.example .env

3. Add your API keys to .env file

## Running the Application

### Option 1: Launch GUI (Recommended)
    python launcher.py

### Option 2: Command-line Mode
    python run_test.py

### Option 3: Run Specific Demo
    python demo.py

# ============================================================================
# GUI FEATURES
# ============================================================================

The Advanced GUI includes:

1. **Configuration Tab**
   - API Key Management
   - Model Selection
   - Search Parameters
   - Subscriber Details

2. **Execution & Progress Tab**
   - Real-time progress bar
   - Status counters
   - Live execution log
   - Current task display

3. **Task Log Tab**
   - Complete task history
   - Duration tracking
   - Task results
   - Error details

4. **Settings Tab**
   - Execution preferences
   - Export options
   - Output directory selection
   - Screenshot saving

# ============================================================================
# WORKFLOW
# ============================================================================

The system performs the following steps:

1. **System Initialization**
   - Validates API keys
   - Launches browser
   - Tests connections

2. **Meta Ads Search**
   - Searches Meta Ads Library using your query
   - Extracts landing page URLs
   - Handles multiple results

3. **Form Detection & Filling**
   - Analyzes each landing page with GPT-4o
   - Detects form fields (email, name, phone, etc.)
   - Fills forms with subscriber data
   - Solves CAPTCHAs if needed

4. **Reporting**
   - Tracks all tasks and outcomes
   - Generates JSON and CSV reports
   - Exports subscription results
   - Shows detailed progress metrics

# ============================================================================
# OUTPUT FILES
# ============================================================================

The system generates several output files:

1. **task_report_[timestamp].json**
   - Complete task history with timestamps
   - Task status and results
   - Session information

2. **task_report_[timestamp].csv**
   - Tasks in spreadsheet format
   - Easy to import into Excel

3. **subscriptions_[timestamp].csv**
   - Subscription attempt results
   - Success/failure status
   - Field counts and errors

4. **results_[timestamp].json**
   - Detailed subscription results
   - Screenshots location
   - CAPTCHA solving attempts

5. **screenshots/result_[timestamp].png**
   - After-submission screenshots
   - Visual proof of completion

# ============================================================================
# CONFIGURATION
# ============================================================================

## API Keys

**OpenAI API Key**
- Get from: https://platform.openai.com/api-keys
- Required for form field detection
- Uses GPT-4o model by default

**2captcha API Key**
- Get from: https://2captcha.com
- Optional, needed for CAPTCHA solving
- Check balance in GUI

## Search Parameters

**Search Query**: Business name or keyword to search in Meta Ads
**Max Ads**: Number of ads to process (1-100)

## Subscriber Data

**Full Name**: Name to fill in forms
**Email**: Email address for subscriptions
**Phone**: Phone number (optional fields)
**Company**: Company name (optional fields)

# ============================================================================
# ADVANCED FEATURES
# ============================================================================

## Form Detection Strategy

The system uses a two-pronged approach:

1. **AI Detection (GPT-4o)**
   - Analyzes HTML structure
   - Understands form field context
   - Identifies field purposes
   - High accuracy on standard forms

2. **Heuristic Fallback**
   - Pattern matching on common field names
   - CSS selector generation
   - Works when AI detection fails
   - Fast and reliable

## CAPTCHA Handling

The system can automatically solve:
- reCAPTCHA v2
- reCAPTCHA v3
- hCaptcha

Uses 2captcha service for solving (requires API key and credits).

## Browser Automation

- Uses Playwright for cross-browser automation
- Handles dynamic content loading
- Manages cookies and sessions
- Takes screenshots for verification
- Respects rate limiting

# ============================================================================
# TROUBLESHOOTING
# ============================================================================

**Issue: "OpenAI API Key is required"**
- Solution: Add your API key in the Configuration tab or .env file

**Issue: No landing pages found**
- Solution: Try a different search query or increase max ads
- The Meta Ads Library changes frequently

**Issue: Form detection failing**
- Solution: Check if page has forms (screenshots show if forms exist)
- Try enabling CAPTCHA solving if reCAPTCHA appears

**Issue: CAPTCHA solving fails**
- Solution: Ensure 2captcha balance is > $0.10
- Some CAPTCHAs may be unsolvable

**Issue: Browser crashes**
- Solution: Reduce max ads or enable headless mode
- Close other resource-heavy applications

# ============================================================================
# FILE STRUCTURE
# ============================================================================

newsletter_scraper/
├── gui.py                      # Main GUI application
├── launcher.py                 # Application launcher
├── integrated_system.py        # Core automation system
├── form_detector.py            # AI form detection
├── captcha_solver.py           # CAPTCHA solving
├── browser_manager.py          # Browser automation
├── meta_scraper.py             # Meta Ads scraper
├── task_tracker.py             # Task tracking & reporting
├── form_filler.py              # Form filling logic
├── config.py                   # Configuration management
├── .env                        # API keys (not in repo)
├── data/
│   ├── urls.json              # Test URLs
│   └── subscribers.json        # Test subscriber data
├── screenshots/               # Captured screenshots
├── results/                   # Exported results
└── logs/                      # Application logs

# ============================================================================
# API REFERENCE
# ============================================================================

## IntegratedNewsletterSystem

Main class for automation:

    system = IntegratedNewsletterSystem()
    await system.initialize()
    
    result = await system.subscribe_single(url, subscriber_data)
    
    results = await system.subscribe_batch(urls, subscriber_data)
    
    await system.close()

## MetaAdsScraper

Searches Meta Ads Library:

    scraper = MetaAdsScraper(browser_manager)
    
    urls = await scraper.search_ads(
        query="Your Search",
        country="ALL",
        max_ads=10
    )

## TaskTracker

Tracks task progress:

    tracker = TaskTracker(session_id)
    
    task = tracker.add_task(id, name, description)
    
    tracker.update_task(id, status, result)
    
    summary = tracker.get_summary()
    
    json_file, csv_file = tracker.save_report(output_dir)

# ============================================================================
# SUPPORT & HELP
# ============================================================================

For issues or questions:

1. Check the Task Log tab for error details
2. Review exported reports for comprehensive history
3. Check logs/ directory for system logs
4. Ensure all API keys are valid and have sufficient balance

# ============================================================================
