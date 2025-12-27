# Getting Started - Newsletter Subscription Automation

## What You Have

A **production-grade, intelligent form-filling system** that can:

✅ Visit multiple websites  
✅ Detect newsletter subscription forms (even with varying HTML)  
✅ Fill forms with subscriber information  
✅ Submit forms automatically  
✅ Track success/failure with detailed logging  

## 5-Minute Quick Start

### 1. Install Dependencies (2 minutes)

```bash
# Navigate to the project directory
cd c:\Users\apoor\bot2\newsletter_scraper

# Install Python packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 2. Configure OpenAI (1 minute)

Edit or create `.env` file:

```env
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4-vision-preview
HEADLESS=true
MIN_DELAY_BETWEEN_REQUESTS=2
```

Get your API key from: https://platform.openai.com/api-keys

### 3. Add Test Data (1 minute)

The system comes with example data. To create it:

```bash
python cli.py init
```

This creates:
- `data/subscribers.json` - Example subscribers
- `data/urls.json` - Example URLs

### 4. Run It (1 minute)

```bash
# Process batch of URLs
python cli.py batch

# Or process a single URL
python cli.py single -url "https://example.com/subscribe" -n "John Doe" -e "john@example.com"
```

That's it! 🎉

## How It Works

### Simple Flowchart

```
┌─────────────────────┐
│  Your Subscriber    │  Name, Email, Company
└──────────┬──────────┘
           │
           ▼
┌─────────────────────────────────────────┐
│  Visit Newsletter Signup Website        │
│  (Using Playwright Browser)             │
└──────────┬──────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│  Detect Form Fields                      │
│  ├─ AI Analysis (with screenshots)       │
│  └─ Heuristic Fallback (pattern matching)│
└──────────┬───────────────────────────────┘
           │
           ▼
┌────────────────────────────────────────┐
│  Fill Form with Subscriber Data        │
│  ├─ Name field                         │
│  ├─ Email field                        │
│  └─ Company field                      │
└──────────┬─────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────┐
│  Click Submit Button                 │
└──────────┬───────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────────┐
│  Verify Success                              │
│  (Check for "thank you", URL changes, etc.)  │
└──────────┬───────────────────────────────────┘
           │
           ▼
┌──────────────────────────────────────────┐
│  Log Result to data/subscriptions.jsonl  │
│  {                                        │
│    "url": "...",                          │
│    "email": "...",                        │
│    "success": true                        │
│  }                                        │
└──────────────────────────────────────────┘
```

## Key Files Explained

### Core Application Files

| File | Purpose |
|------|---------|
| `main.py` | Main orchestrator - coordinates everything |
| `browser_manager.py` | Controls Playwright browser |
| `form_detector.py` | Finds form fields using AI + heuristics |
| `form_filler.py` | Fills and submits forms |
| `config.py` | Configuration management |
| `cli.py` | Command-line interface |
| `utils.py` | Helper functions and logging |

### Documentation

| File | Purpose |
|------|---------|
| `README.md` | Overview and features |
| `SETUP.md` | Detailed installation guide |
| `ARCHITECTURE.md` | Technical design and patterns |
| `GETTING_STARTED.md` | This file - quick reference |

### Data Files

| File | Purpose |
|------|---------|
| `data/subscribers.json` | List of subscribers (name, email, company) |
| `data/urls.json` | List of URLs to visit |
| `data/subscriptions.jsonl` | Results (auto-created) |
| `logs/scraper.log` | Detailed execution logs |

## Configuration Options

### Most Important Settings

```env
# Your OpenAI API key (REQUIRED for AI detection)
OPENAI_API_KEY=sk-...

# Show browser window (set to 'false' for debugging)
HEADLESS=true

# Seconds to wait between URLs (be respectful!)
MIN_DELAY_BETWEEN_REQUESTS=2
```

### Less Common Settings

```env
# Model to use (usually don't change)
OPENAI_MODEL=gpt-4-vision-preview

# Milliseconds to wait for page to load
TIMEOUT=30000
WAIT_FOR_LOAD=5000

# How many times to retry filling a field
MAX_RETRIES=3

# Console output level: DEBUG, INFO, WARNING, ERROR
LOG_LEVEL=INFO
```

## Common Tasks

### Run with Example Data

```bash
python cli.py batch
```

### Process a Single URL

```bash
python cli.py single \
  -url https://example.com/subscribe \
  -n "John Doe" \
  -e john@example.com \
  -c "Acme Corp" \
  --ai
```

### View Configuration

```bash
python cli.py config
```

### Create Example Files

```bash
python cli.py init
```

### Enable AI Detection

Add `--ai` flag:

```bash
python cli.py batch --ai
```

### Enable Screenshots

Add `--screenshots` flag (useful for debugging):

```bash
python cli.py batch --screenshots
```

## Understanding Results

### Success Response

```json
{
  "url": "https://example.com/subscribe",
  "email": "john@example.com",
  "success": true,
  "error_message": null,
  "timestamp": "2024-12-24T10:30:45.123456",
  "detection_method": "ai",
  "form_fields_found": 3
}
```

### Failed Response

```json
{
  "url": "https://example.com/subscribe",
  "email": "john@example.com",
  "success": false,
  "error_message": "No form fields detected",
  "timestamp": "2024-12-24T10:30:45.123456",
  "detection_method": "heuristic",
  "form_fields_found": 0
}
```

### Check Results

```bash
# View all results
cat data/subscriptions.jsonl

# Count successes
grep '"success": true' data/subscriptions.jsonl | wc -l

# Pretty print
cat data/subscriptions.jsonl | python -m json.tool
```

## Form Detection Explained

### AI Method (Recommended)

- Uses OpenAI's GPT-4 Vision API
- Analyzes HTML AND screenshot
- Works with complex, non-standard forms
- Cost: ~$0.01-0.05 per form
- Slow: 2-3 seconds per form

**Enable:**
```bash
python cli.py batch --ai
```

### Heuristic Method (Fallback)

- Uses pattern matching
- Looks for keywords: "email", "name", "company"
- Analyzes HTML attributes (id, name, placeholder)
- Cost: Free
- Fast: < 1 second per form

**Enable:** (Default, no flag needed)
```bash
python cli.py batch
```

### How It Decides

```
1. Try AI detection (if API key configured)
   ├─ Found good fields? → Use them
   └─ Failed? → Fall back to heuristic
2. Try heuristic detection
   ├─ Found fields? → Use them
   └─ Failed? → Log error and skip
```

## Troubleshooting

### Problem: "OPENAI_API_KEY not set"

**Fix:**
```bash
# Edit .env file
nano .env
# Add: OPENAI_API_KEY=sk-your-key
```

### Problem: "No form fields detected"

**Try:**
1. Check if form is visible in screenshot: Look for `form_before_fill.png`
2. Enable debugging: `LOG_LEVEL=DEBUG python cli.py batch`
3. Try AI detection: Add `--ai` flag
4. Increase timeout: `TIMEOUT=60000` in `.env`

### Problem: "Timeout: Navigation to URL failed"

**Try:**
```env
TIMEOUT=60000
WAIT_FOR_LOAD=10000
```

### Problem: "Browser not found"

**Fix:**
```bash
playwright install chromium
```

## Performance Tips

### For Speed

```env
HEADLESS=true
MIN_DELAY_BETWEEN_REQUESTS=1
WAIT_FOR_LOAD=2000
```

### For Accuracy

```env
MIN_DELAY_BETWEEN_REQUESTS=3
WAIT_FOR_LOAD=10000
# Enable screenshots for debugging
```

### For Production

```env
HEADLESS=true
MIN_DELAY_BETWEEN_REQUESTS=3
LOG_LEVEL=WARNING
```

## Security Notes

✅ **Safe to Use When:**
- You have permission to subscribe
- Testing your own forms
- Authorized market research
- Internal business use

❌ **Do Not Use For:**
- Unauthorized scraping
- Spam campaigns
- Privacy violations
- TOS violations

## Next Steps

1. **Install** - Run the setup (see above)
2. **Test** - Try with 1-2 URLs first
3. **Monitor** - Check logs and results
4. **Scale** - Gradually increase URLs and subscribers
5. **Optimize** - Adjust settings based on results

## Useful Commands

```bash
# Setup
pip install -r requirements.txt
playwright install chromium

# Run
python cli.py batch
python cli.py single -url "..." -n "..." -e "..."

# Debug
LOG_LEVEL=DEBUG python cli.py batch
tail -f logs/scraper.log

# View results
cat data/subscriptions.jsonl | python -m json.tool | head -50
grep '"success": true' data/subscriptions.jsonl | wc -l
```

## Example Workflow

```bash
# 1. Create examples
python cli.py init

# 2. Check config
python cli.py config

# 3. Test with one URL
python cli.py single \
  -url "https://example-newsletter.com/subscribe" \
  -n "Test User" \
  -e "test@example.com"

# 4. Check results
cat data/subscriptions.jsonl

# 5. If successful, run batch
python cli.py batch

# 6. Monitor
tail -f logs/scraper.log

# 7. Analyze
grep '"success": true' data/subscriptions.jsonl | wc -l
```

## Architecture Overview

The system consists of 4 main components:

1. **BrowserManager** - Controls browser navigation and interaction
2. **FormDetector** - Finds form fields (AI + heuristics)
3. **FormFiller** - Fills and submits forms
4. **ResultLogger** - Records outcomes

They work together in a pipeline: Navigate → Detect → Fill → Submit → Log

For detailed technical info, see `ARCHITECTURE.md`

## Getting Help

1. **Check logs**: `tail -f logs/scraper.log`
2. **Enable debugging**: Set `LOG_LEVEL=DEBUG` in `.env`
3. **Test single URL**: Use `python cli.py single` command
4. **Review documentation**:
   - `README.md` - Features overview
   - `SETUP.md` - Installation details
   - `ARCHITECTURE.md` - Technical design

## Cost Estimation

Using AI detection with OpenAI's Vision API:

- **Per form analyzed**: $0.01 - $0.05
- **100 forms**: $1 - $5
- **1000 forms**: $10 - $50

Using heuristic detection (free):
- **Cost**: $0 (but may miss complex forms)

Recommended approach:
- Start with free heuristic method
- Use AI for complex forms that fail

## Summary

You now have a complete, production-ready system that:

✅ Automates newsletter subscriptions  
✅ Handles varying HTML structures  
✅ Detects forms intelligently  
✅ Respects rate limits  
✅ Tracks results  
✅ Logs everything  

Ready to get started? Run: `python cli.py init` → `python cli.py batch`

---

**Questions?** Check the full documentation in README.md, SETUP.md, or ARCHITECTURE.md

**Version**: 1.0.0  
**Last Updated**: December 2024
