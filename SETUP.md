# Setup & Installation Guide

## System Requirements

- **Python**: 3.9 or higher
- **OS**: Windows, macOS, or Linux
- **RAM**: 2GB minimum (4GB recommended)
- **Disk**: 500MB for browsers + dependencies
- **Network**: Stable internet connection

## Step-by-Step Installation

### 1. Clone or Download the Project

```bash
cd /path/to/newsletter_scraper
```

### 2. Create Virtual Environment (Recommended)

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

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **playwright** (1.40+) - Browser automation
- **openai** (1.3+) - AI-based form detection
- **python-dotenv** (1.0+) - Environment management
- **requests** (2.31+) - HTTP utilities
- **pydantic** (2.0+) - Data validation
- **aiohttp** (3.9+) - Async HTTP

### 4. Install Playwright Browsers

Playwright requires browser binaries to be installed:

```bash
playwright install chromium
```

On some systems, you may need:
```bash
playwright install-deps chromium
```

### 5. Set Up Environment Variables

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Edit `.env` and add your configuration:

```env
# REQUIRED: Get from https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-your-actual-key-here

# Optional: Usually this is the default
OPENAI_MODEL=gpt-4-vision-preview

# Browser options
HEADLESS=true
TIMEOUT=30000
WAIT_FOR_LOAD=5000

# Rate limiting (be respectful!)
MIN_DELAY_BETWEEN_REQUESTS=2
MAX_RETRIES=3

# Logging
LOG_LEVEL=INFO
```

### 6. Prepare Input Data

#### Option A: Use Example Files

```bash
python cli.py init
```

This creates:
- `data/subscribers.json` - Example subscriber list
- `data/urls.json` - Example URLs

#### Option B: Create Your Own Files

**data/subscribers.json:**
```json
[
  {
    "name": "Your Name",
    "email": "your.email@company.com",
    "company": "Your Company"
  }
]
```

**data/urls.json:**
```json
[
  "https://newsletter.example.com/subscribe",
  "https://blog.example.com/email-signup"
]
```

### 7. Verify Installation

Test everything is working:

```bash
# Check configuration
python cli.py config

# Should output something like:
# Current Configuration:
# --------------------------------------------------
# headless                       True
# timeout                        30000
# wait_for_load                  5000
# min_delay                      2
# max_retries                    3
# --------------------------------------------------
# Log Level: INFO
# OpenAI API Key: ✓ Set
```

## Running the Application

### Option 1: Using CLI (Recommended)

#### Process Batch of URLs

```bash
python cli.py batch -u data/urls.json -s data/subscribers.json
```

With AI detection:
```bash
python cli.py batch -u data/urls.json -s data/subscribers.json --ai
```

With screenshots:
```bash
python cli.py batch -u data/urls.json -s data/subscribers.json --ai --screenshots
```

#### Process Single URL

```bash
python cli.py single \
  -url https://example.com/subscribe \
  -n "John Doe" \
  -e john@example.com \
  -c "Acme Corp" \
  --ai
```

#### Create Example Files

```bash
python cli.py init
```

#### View Configuration

```bash
python cli.py config
```

### Option 2: Using Python Directly

Create a script `run_scraper.py`:

```python
import asyncio
from pathlib import Path
from config import Config
from main import NewsletterScraper
from form_filler import SubscriberData
from utils import load_url_list, load_subscriber_list

async def main():
    # Initialize
    config = Config
    config.validate()
    
    scraper = NewsletterScraper(config)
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
        
        # Summary
        successful = sum(1 for r in results if r.success)
        print(f"\n✓ {successful}/{len(results)} successful")
    
    finally:
        await scraper.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
```

Run it:
```bash
python run_scraper.py
```

## Configuration Guide

### OpenAI API Setup

1. Go to https://platform.openai.com/api-keys
2. Sign in with your account
3. Create a new API key
4. Copy and paste into `.env`:
   ```env
   OPENAI_API_KEY=sk-...
   ```

### Browser Options

**HEADLESS=true** (Recommended for production)
- Runs browser in the background
- Faster execution
- Less detectable as automation

**HEADLESS=false** (Debugging)
- Shows browser window
- Visual verification
- Slower execution

### Timeouts

**TIMEOUT=30000** (ms)
- Page load timeout
- Increase if sites are slow
- Decrease for faster failures

**WAIT_FOR_LOAD=5000** (ms)
- Initial page load wait
- Additional time after navigation
- For JavaScript-heavy sites

### Rate Limiting

**MIN_DELAY_BETWEEN_REQUESTS=2** (seconds)
- Delay between URL processing
- Increase to be more respectful
- Recommended: 2-5 seconds

**MAX_RETRIES=3**
- Retry attempts for failed field fills
- Increase for unreliable forms
- Keep low to save time

### Logging

**LOG_LEVEL** options:
- `DEBUG` - Detailed information
- `INFO` - General information (default)
- `WARNING` - Only warnings and errors
- `ERROR` - Only errors

## Troubleshooting

### Issue: "OPENAI_API_KEY not set"

**Solution:**
```bash
# Check if .env exists and is correct
cat .env

# Verify API key
echo $OPENAI_API_KEY  # On Linux/Mac
echo %OPENAI_API_KEY% # On Windows
```

### Issue: "Browser not found"

**Solution:**
```bash
# Reinstall browsers
playwright install chromium

# On Linux, may need dependencies
playwright install-deps
```

### Issue: "Failed to navigate to URL"

**Possible causes:**
- URL is incorrect
- Website is blocking automated access
- Network issue
- Timeout too short

**Solutions:**
```bash
# Increase timeout in .env
TIMEOUT=60000

# Increase initial wait
WAIT_FOR_LOAD=10000

# Enable debugging
LOG_LEVEL=DEBUG
```

### Issue: "No form fields detected"

**Solutions:**

1. **Check if screenshot was taken:**
   - Look for `form_before_fill.png`
   - Verify form is visible

2. **Increase AI confidence threshold:**
   - Edit `form_detector.py` line ~150
   - Lower confidence minimum

3. **Add custom heuristics:**
   - Edit `form_detector.py`
   - Add form-specific patterns

4. **Enable debugging:**
   ```bash
   LOG_LEVEL=DEBUG python cli.py single -url "https://..." -n "Test" -e "test@test.com" --ai
   ```

### Issue: "Timeout: Navigation to URL failed"

**Solutions:**
- Website is slow: Increase `TIMEOUT`
- JavaScript-heavy: Increase `WAIT_FOR_LOAD`
- Cloudflare protection: May require special handling

### Issue: "Module not found"

**Solution:**
```bash
# Verify virtual environment is activated
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## Monitoring & Logs

### View Live Logs

```bash
tail -f logs/scraper.log
```

### View Results

```bash
# Pretty print results
cat data/subscriptions.jsonl | python -m json.tool | head -50

# Count successful subscriptions
grep '"success": true' data/subscriptions.jsonl | wc -l

# Find failed subscriptions
grep '"success": false' data/subscriptions.jsonl
```

### Export Results to CSV

Create `export_results.py`:
```python
import json
import csv

with open("data/subscriptions.jsonl", "r") as f:
    with open("results.csv", "w", newline="") as csv_file:
        writer = None
        for line in f:
            result = json.loads(line)
            if not writer:
                writer = csv.DictWriter(csv_file, fieldnames=result.keys())
                writer.writeheader()
            writer.writerow(result)

print("✓ Results exported to results.csv")
```

Run it:
```bash
python export_results.py
```

## Best Practices

### Before Running

1. ✅ Test with 1-2 URLs first
2. ✅ Start with heuristic detection (no AI)
3. ✅ Increase delay between requests
4. ✅ Review subscriber data for accuracy

### During Execution

1. ✅ Monitor first few results
2. ✅ Check `logs/scraper.log` for errors
3. ✅ Don't exceed rate limits
4. ✅ Respect website policies

### After Running

1. ✅ Review results in `data/subscriptions.jsonl`
2. ✅ Analyze error patterns
3. ✅ Archive logs and results
4. ✅ Update configuration if needed

## Performance Tuning

### For Speed

```env
HEADLESS=true
MIN_DELAY_BETWEEN_REQUESTS=1
WAIT_FOR_LOAD=2000
TIMEOUT=15000
```

### For Accuracy

```env
HEADLESS=false  # See what's happening
MIN_DELAY_BETWEEN_REQUESTS=3
WAIT_FOR_LOAD=10000
TIMEOUT=60000
```

### For Production

```env
HEADLESS=true
MIN_DELAY_BETWEEN_REQUESTS=3
WAIT_FOR_LOAD=5000
TIMEOUT=30000
LOG_LEVEL=WARNING
```

## Maintenance

### Weekly

- Check `logs/scraper.log` for patterns
- Review failed subscriptions
- Update success metrics

### Monthly

- Rotate old logs
- Analyze form detection accuracy
- Update AI detection if needed

### As Needed

- Update dependencies: `pip install -r requirements.txt --upgrade`
- Test with new target websites
- Adjust heuristics for new patterns

## Getting Help

1. **Check Logs**: `logs/scraper.log`
2. **Review Results**: `data/subscriptions.jsonl`
3. **Enable Debug**: `LOG_LEVEL=DEBUG`
4. **Test Single URL**: `python cli.py single -url "..." -n "Test" -e "test@test.com"`

## Next Steps

After successful setup:

1. **Test with Known Forms**: Use well-structured subscription forms first
2. **Gather Metrics**: Track success rates by URL
3. **Refine Detection**: Adjust heuristics based on failures
4. **Scale Up**: Gradually increase URL and subscriber lists
5. **Automate**: Schedule regular runs with cron/Task Scheduler

---

**Note**: Always ensure you have explicit permission to subscribe to these newsletters. This tool is for authorized, legitimate use only.
