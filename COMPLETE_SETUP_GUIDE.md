# 📖 Complete Step-by-Step Setup & Usage Guide

## Overview

This is a **Newsletter Subscription Automation Tool** that automatically:
- Visits websites with newsletter signup forms
- Detects form fields using AI or heuristics
- Fills forms with subscriber information
- Submits forms
- Tracks results

---

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Getting API Keys](#getting-api-keys)
5. [Preparing Data](#preparing-data)
6. [Running the Application](#running-the-application)
7. [Examples](#examples)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

**Check your system has:**
- Python 3.9 or higher
- Internet connection
- Administrator access (for installing Python packages)

**Check Python version:**
```bash
python --version
```

Should show Python 3.9 or higher. If not, [download Python](https://www.python.org/downloads/)

---

## Installation

### Step 1: Navigate to Project Directory

```bash
cd c:\Users\apoor\bot2\newsletter_scraper
```

### Step 2: Create Virtual Environment (Optional but Recommended)

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

This isolates the project dependencies from your system Python.

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `playwright` - Browser automation
- `openai` - AI form detection
- `python-dotenv` - Configuration management
- `requests` - HTTP utilities
- `pydantic` - Data validation
- `aiohttp` - Async networking

### Step 4: Install Playwright Browser

```bash
playwright install chromium
```

This downloads the Chromium browser (~100MB) needed for automation.

**Note:** This may take 2-5 minutes. If you see errors about missing system dependencies on Linux, run:
```bash
playwright install-deps chromium
```

### Step 5: Verify Installation

```bash
python cli.py config
```

You should see output like:
```
Current Configuration:
--------------------------------------------------
headless                       True
timeout                        30000
wait_for_load                  5000
min_delay                      2
max_retries                    3
--------------------------------------------------
Log Level: INFO
OpenAI API Key: ✗ Not Set
```

---

## Configuration

### Step 1: Create `.env` File

Create a new file named `.env` in the project directory (same location as `cli.py`):

```bash
# Windows - Create an empty file
type nul > .env
```

Or create it manually in your text editor.

### Step 2: Add Configuration

Edit the `.env` file and add these settings:

```env
# REQUIRED: OpenAI API Key (see next section for how to get this)
OPENAI_API_KEY=sk-your-actual-key-here

# Optional: Model (this is usually correct)
OPENAI_MODEL=gpt-4-vision-preview

# Browser Settings
HEADLESS=true
TIMEOUT=30000
WAIT_FOR_LOAD=5000

# Rate Limiting (be respectful to websites)
MIN_DELAY_BETWEEN_REQUESTS=2
MAX_RETRIES=3

# Logging
LOG_LEVEL=INFO
```

**Configuration Explanation:**

| Setting | Value | Meaning |
|---------|-------|---------|
| `OPENAI_API_KEY` | `sk-...` | Your OpenAI API key (get from OpenAI dashboard) |
| `OPENAI_MODEL` | `gpt-4-vision-preview` | AI model to use (leave as-is) |
| `HEADLESS` | `true` \| `false` | Run browser in background (`true`) or show window (`false`) |
| `TIMEOUT` | `30000` | Page load timeout in milliseconds |
| `WAIT_FOR_LOAD` | `5000` | Wait time after page load in milliseconds |
| `MIN_DELAY_BETWEEN_REQUESTS` | `2` | Seconds to wait between processing URLs |
| `MAX_RETRIES` | `3` | How many times to retry if form filling fails |
| `LOG_LEVEL` | `INFO` | Logging detail: `DEBUG`, `INFO`, `WARNING`, `ERROR` |

---

## Getting API Keys

### OpenAI API Key (Required for AI Form Detection)

This is needed for the system to intelligently detect form fields.

**Step-by-step:**

1. Go to: https://platform.openai.com/api-keys

2. Sign in with your OpenAI account (create one if needed)

3. Click **"+ Create new secret key"**

4. Copy the key (it looks like: `sk-proj-XXXXX...`)

5. Paste into your `.env` file:
   ```env
   OPENAI_API_KEY=sk-proj-XXXXX...
   ```

6. Save the `.env` file

**Important:**
- Keep this key **secret** - never share it
- You'll be charged by OpenAI for API usage (~$0.01-0.05 per form)
- Get pricing info: https://openai.com/pricing

**Test your key:**
```bash
python cli.py config
```

You should see:
```
OpenAI API Key: ✓ Set
```

---

## Preparing Data

### Option A: Use Example Files (Quick Start)

```bash
python cli.py init
```

This creates:
- `data/subscribers.json` - Example subscribers
- `data/urls.json` - Example URLs

Then skip to "Running the Application"

---

### Option B: Create Your Own Files

#### Create `data/subscribers.json`

Create a file at: `c:\Users\apoor\bot2\newsletter_scraper\data\subscribers.json`

```json
[
  {
    "name": "John Doe",
    "email": "john.doe@example.com",
    "company": "Acme Corp"
  },
  {
    "name": "Jane Smith",
    "email": "jane.smith@example.com",
    "company": "Tech Solutions"
  }
]
```

**File format:**
- Must be valid JSON
- Array of subscriber objects
- Required fields: `name`, `email`
- Optional field: `company`

#### Create `data/urls.json`

Create a file at: `c:\Users\apoor\bot2\newsletter_scraper\data\urls.json`

```json
[
  "https://example.com/newsletter",
  "https://blog.sample.com/subscribe",
  "https://company.io/email-signup"
]
```

**File format:**
- Must be valid JSON
- Array of URLs (strings)
- Each URL should have a newsletter/subscription form

**Tips for finding URLs:**
- Look for "Newsletter", "Subscribe", "Email Signup" links on websites
- Usually at the bottom of the page (footer)
- Check `/subscribe`, `/newsletter`, `/email-signup` paths

---

## Running the Application

### Option 1: Process Batch (Recommended)

Process multiple URLs with subscriber data:

```bash
python cli.py batch -u data/urls.json -s data/subscribers.json
```

**With AI detection (more accurate):**
```bash
python cli.py batch -u data/urls.json -s data/subscribers.json --ai
```

**With screenshots (for debugging):**
```bash
python cli.py batch -u data/urls.json -s data/subscribers.json --ai --screenshots
```

**Output:**
- Console summary with results
- Log file at: `logs/scraper.log`
- Results file at: `data/subscriptions.jsonl`

---

### Option 2: Process Single URL

Subscribe a single person to a specific URL:

```bash
python cli.py single \
  -url "https://example.com/subscribe" \
  -n "John Doe" \
  -e "john@example.com" \
  -c "Acme Corp"
```

**With AI detection:**
```bash
python cli.py single \
  -url "https://example.com/subscribe" \
  -n "John Doe" \
  -e "john@example.com" \
  -c "Acme Corp" \
  --ai
```

**Note:** 
- `-url` (required): Website URL with signup form
- `-n` (required): Subscriber name
- `-e` (required): Subscriber email
- `-c` (optional): Subscriber company
- `--ai` (optional): Use AI form detection

---

### Option 3: View Configuration

Check what settings are loaded:

```bash
python cli.py config
```

This shows:
- Browser settings
- Rate limiting settings
- Log level
- Whether OpenAI API key is set

---

## Examples

### Example 1: Quick Test with One URL

```bash
python cli.py single \
  -url "https://www.example.com/subscribe" \
  -n "Test User" \
  -e "test@example.com" \
  --ai
```

### Example 2: Batch Processing with AI

```bash
python cli.py batch \
  -u data/urls.json \
  -s data/subscribers.json \
  --ai
```

### Example 3: Create Example Files and Run

```bash
# Create example data
python cli.py init

# Run with example data
python cli.py batch -u data/urls.json -s data/subscribers.json --ai
```

### Example 4: Process with Screenshots (for Debugging)

```bash
python cli.py batch \
  -u data/urls.json \
  -s data/subscribers.json \
  --ai \
  --screenshots
```

This saves screenshots in `screenshots/` folder to help debug form detection.

---

## Understanding Results

### Output Files

After running, check these locations:

**Console Output:**
```
✓ john@example.com          https://example.com/subscribe
✗ jane@example.com          https://blog.example.com/subscribe
  └─ Error: Form not found

==================================================
Total Attempts: 2
Successful: 1
Failed: 1
Success Rate: 50.0%
==================================================
```

**Log File:** `logs/scraper.log`
- Detailed execution logs
- Error messages with timestamps

**Results File:** `data/subscriptions.jsonl`
- One JSON object per line
- Contains success/failure details for each attempt

Example line:
```json
{"url": "https://example.com/subscribe", "email": "john@example.com", "success": true, "method": "ai", "timestamp": "2025-01-15T10:30:45"}
```

---

## Troubleshooting

### Problem: "OPENAI_API_KEY not set"

**Solution:**
1. Check `.env` file exists: `ls -la .env`
2. Check format: `OPENAI_API_KEY=sk-...` (no spaces, no quotes)
3. Run again: `python cli.py config`

**Verify:**
```bash
python cli.py config
```

Should show: `OpenAI API Key: ✓ Set`

---

### Problem: "ModuleNotFoundError: No module named 'playwright'"

**Solution:**
```bash
pip install -r requirements.txt
playwright install chromium
```

Then try again.

---

### Problem: Playwright browser not found

**Solution:**
```bash
playwright install chromium
```

If that fails, try:
```bash
playwright install-deps chromium
playwright install chromium
```

---

### Problem: "No such file or directory: data/urls.json"

**Solution:**

Create the file first:
```bash
python cli.py init
```

Or create manually:
```json
["https://example.com/subscribe"]
```

---

### Problem: Form detection not working

**Solution 1:** Use AI detection with `--ai` flag:
```bash
python cli.py single -url "..." -n "..." -e "..." --ai
```

**Solution 2:** Check timeout settings in `.env`:
```env
TIMEOUT=60000
WAIT_FOR_LOAD=10000
```

**Solution 3:** Take screenshots to debug:
```bash
python cli.py batch ... --screenshots
```

Then check `screenshots/` folder.

---

### Problem: Getting rate-limited by website

**Solution:** Increase delay between requests in `.env`:
```env
MIN_DELAY_BETWEEN_REQUESTS=5
```

Or increase the wait time:
```env
WAIT_FOR_LOAD=10000
```

---

### Problem: "Connection refused" or timeout errors

**Solution:**
1. Check internet connection
2. Check URL is valid and accessible
3. Increase timeout in `.env`:
   ```env
   TIMEOUT=60000
   ```
4. Check if website blocks automation

---

## Advanced Usage

### Running Without CLI

Create a Python script `run_custom.py`:

```python
import asyncio
from pathlib import Path
from config import Config
from main import NewsletterScraper
from form_filler import SubscriberData
from utils import load_url_list, load_subscriber_list

async def main():
    # Initialize
    Config.validate()
    scraper = NewsletterScraper(Config)
    await scraper.browser.initialize()
    
    try:
        # Load data
        urls = load_url_list(Path("data/urls.json"))
        subscribers = load_subscriber_list(Path("data/subscribers.json"))
        
        # Process
        results = await scraper.process_batch(
            urls,
            subscribers,
            use_ai_detection=True,
            take_screenshots=False
        )
        
        # Print results
        for result in results:
            print(f"{result.email}: {'SUCCESS' if result.success else 'FAILED'}")
    
    finally:
        await scraper.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
```

Run it:
```bash
python run_custom.py
```

---

## Quick Reference

### Commands Cheat Sheet

```bash
# Show configuration
python cli.py config

# Create example files
python cli.py init

# Process batch
python cli.py batch -u data/urls.json -s data/subscribers.json --ai

# Process single URL
python cli.py single -url "https://example.com" -n "John" -e "john@example.com" --ai

# Process with screenshots
python cli.py batch -u data/urls.json -s data/subscribers.json --ai --screenshots

# Activate virtual environment (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright
playwright install chromium
```

---

## Common Use Cases

### Use Case 1: Subscribe Employees to Newsletters

1. Create `data/subscribers.json` with employee list
2. Create `data/urls.json` with newsletter URLs
3. Run:
   ```bash
   python cli.py batch -u data/urls.json -s data/subscribers.json --ai
   ```

### Use Case 2: Test Newsletter Signup

1. Run single test:
   ```bash
   python cli.py single \
     -url "https://example.com/subscribe" \
     -n "Test" \
     -e "test@example.com" \
     --ai
   ```

### Use Case 3: Monitor Form Detection

1. Run with screenshots:
   ```bash
   python cli.py batch \
     -u data/urls.json \
     -s data/subscribers.json \
     --ai \
     --screenshots
   ```
2. Check `screenshots/` folder

### Use Case 4: Debug Failed Subscriptions

1. Check logs:
   ```bash
   type logs/scraper.log
   ```
2. Check results:
   ```bash
   type data/subscriptions.jsonl
   ```
3. Increase timeouts in `.env`:
   ```env
   TIMEOUT=60000
   WAIT_FOR_LOAD=10000
   ```

---

## Getting Help

- Check `README.md` for features
- Check `ARCHITECTURE.md` for technical details
- Check logs at `logs/scraper.log` for errors
- Check screenshots at `screenshots/` for visual debugging

---

## Summary

**To get started in 5 minutes:**

1. Install dependencies: `pip install -r requirements.txt`
2. Install browser: `playwright install chromium`
3. Get OpenAI key: https://platform.openai.com/api-keys
4. Create `.env` with your key
5. Run: `python cli.py batch -u data/urls.json -s data/subscribers.json --ai`

**That's it!** 🎉
