# Implementation Checklist & Verification Guide

This document helps you verify that everything is set up correctly and provides a checklist for different operational scenarios.

---

## ✅ Installation Verification Checklist

### Environment & Dependencies

- [ ] Python 3.9+ installed
  ```bash
  python --version
  # Should show Python 3.9 or higher
  ```

- [ ] Virtual environment created (recommended)
  ```bash
  python -m venv venv
  # Windows: venv\Scripts\activate
  # macOS/Linux: source venv/bin/activate
  ```

- [ ] All packages installed
  ```bash
  pip install -r requirements.txt
  # Should complete without errors
  ```

- [ ] Playwright browsers installed
  ```bash
  playwright install chromium
  # Should download and install browser binaries
  ```

### Configuration

- [ ] `.env` file created
  ```bash
  cp .env.example .env
  ```

- [ ] `OPENAI_API_KEY` configured in `.env`
  ```bash
  # Edit .env and add your key from:
  # https://platform.openai.com/api-keys
  ```

- [ ] Configuration validated
  ```bash
  python cli.py config
  # Should show your settings
  ```

### Data Files

- [ ] `data/` directory exists
  ```bash
  ls -la data/
  # Should show: subscribers.json, urls.json
  ```

- [ ] `data/subscribers.json` is valid JSON
  ```bash
  cat data/subscribers.json | python -m json.tool
  # Should pretty-print without errors
  ```

- [ ] `data/urls.json` is valid JSON
  ```bash
  cat data/urls.json | python -m json.tool
  # Should pretty-print without errors
  ```

---

## ✅ Operational Checklists

### Before First Run

- [ ] Reviewed [GETTING_STARTED.md](GETTING_STARTED.md)
- [ ] Reviewed [README.md](README.md) features section
- [ ] Verified `.env` configuration
- [ ] Tested with 1-2 URLs first (not full batch)
- [ ] Checked that subscriber emails are valid
- [ ] Ensured website access (no firewalls blocking)
- [ ] Noted API key has sufficient credits ($5+ recommended)

### Single URL Test

Run this to test basic functionality:

```bash
python cli.py single \
  -url "https://example.com/subscribe" \
  -n "Test User" \
  -e "test@example.com" \
  -c "Test Company"
```

Then verify:
- [ ] Command completed without crashing
- [ ] Logs show no critical errors
- [ ] Result appears in `data/subscriptions.jsonl`
- [ ] Form was detected (check if fields > 0)

### Batch Processing

Prepare for batch run:

- [ ] Added real URLs to `data/urls.json`
- [ ] Added real subscribers to `data/subscribers.json`
- [ ] Increased `MIN_DELAY_BETWEEN_REQUESTS` (recommended 2-3s)
- [ ] Set `LOG_LEVEL=INFO` for monitoring
- [ ] Have monitor open to watch logs:
  ```bash
  tail -f logs/scraper.log
  ```

Run batch:
```bash
python cli.py batch --ai
```

Monitor:
- [ ] Browser opening/closing as expected
- [ ] Pages loading without timeout errors
- [ ] Forms being detected
- [ ] Fields being filled
- [ ] Results appearing in results file

### AI Detection Tests

Test AI-based form detection:

```bash
python cli.py batch --ai --screenshots
```

Verify:
- [ ] Takes longer (2-3s per form)
- [ ] Screenshots created (`form_before_fill.png`, `form_after_fill.png`)
- [ ] AI detection method logged
- [ ] Better field detection on complex forms

### Error Scenarios

Test error handling:

Test 1 - Invalid URL:
```bash
python cli.py single \
  -url "https://invalid-url-that-does-not-exist.com" \
  -n "Test" \
  -e "test@example.com"
```

Verify:
- [ ] Error is logged
- [ ] Result shows success=false
- [ ] Error message is descriptive
- [ ] Program doesn't crash

Test 2 - Timeout:
```bash
# In .env, temporarily set:
TIMEOUT=500
# Then run a test
python cli.py single -url "https://example.com" -n "Test" -e "test@example.com"
# Restore TIMEOUT=30000
```

Verify:
- [ ] Timeout is logged
- [ ] Program recovers gracefully

---

## ✅ Post-Run Checklists

### Verify Results

After running batch:

```bash
# Check how many records
wc -l data/subscriptions.jsonl

# Pretty print first result
head -1 data/subscriptions.jsonl | python -m json.tool

# Count successes
grep '"success": true' data/subscriptions.jsonl | wc -l

# Find failures
grep '"success": false' data/subscriptions.jsonl | head -5
```

Checklist:
- [ ] All URLs processed (count == expected)
- [ ] Success rate is reasonable (> 60% expected)
- [ ] Error messages are informative
- [ ] All results have timestamps
- [ ] Detection methods recorded

### Review Logs

```bash
# Check for errors
grep ERROR logs/scraper.log | head -10

# Check for warnings
grep WARNING logs/scraper.log | head -10

# Review summary
tail -20 logs/scraper.log
```

Checklist:
- [ ] No unexpected errors
- [ ] Warnings are expected
- [ ] Processing completed normally
- [ ] All URLs were processed

### Analysis

```bash
# Get success statistics
python << 'EOF'
import json
success = 0
failed = 0
with open('data/subscriptions.jsonl', 'r') as f:
    for line in f:
        result = json.loads(line)
        if result['success']:
            success += 1
        else:
            failed += 1

print(f"Total: {success + failed}")
print(f"Success: {success}")
print(f"Failed: {failed}")
print(f"Rate: {success/(success+failed)*100:.1f}%")
EOF
```

Checklist:
- [ ] Success rate calculated
- [ ] Recorded for future reference
- [ ] Plan created to improve rate if needed

---

## ✅ Configuration Optimization Checklist

### Performance Tuning

If processing is too slow:
- [ ] Set `HEADLESS=true` (if not already)
- [ ] Reduce `WAIT_FOR_LOAD` to 2000-3000
- [ ] Reduce `MIN_DELAY_BETWEEN_REQUESTS` to 1
- [ ] Use heuristic detection (remove `--ai` flag)
- [ ] Disable screenshots

If processing is failing (low success rate):
- [ ] Increase `TIMEOUT` to 45000-60000
- [ ] Increase `WAIT_FOR_LOAD` to 8000-10000
- [ ] Increase `MIN_DELAY_BETWEEN_REQUESTS` to 3-5
- [ ] Use AI detection (`--ai` flag)
- [ ] Enable screenshots for debugging

### Resource Management

If hitting memory/file limits:
- [ ] Process in smaller batches
- [ ] Rotate logs: `mv logs/scraper.log logs/scraper.backup.log`
- [ ] Archive results: Copy `subscriptions.jsonl` to backup
- [ ] Restart browser between batches

---

## ✅ Maintenance Checklist (Weekly)

- [ ] Check log file size
  ```bash
  ls -lh logs/scraper.log
  # If > 50MB, archive and restart
  ```

- [ ] Review success rates
  ```bash
  grep -c '"success": true' data/subscriptions.jsonl
  ```

- [ ] Check for error patterns
  ```bash
  grep ERROR logs/scraper.log | tail -20
  ```

- [ ] Verify API key still works
  ```bash
  python cli.py config
  # Check if OpenAI API Key shows: ✓ Set
  ```

- [ ] Update URLs if needed
  ```bash
  # Review data/urls.json for dead links
  ```

---

## ✅ Troubleshooting Checklist

### If Nothing Works

1. [ ] Restart virtual environment
   ```bash
   deactivate
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

2. [ ] Reinstall dependencies
   ```bash
   pip install -r requirements.txt --upgrade
   ```

3. [ ] Reinstall browsers
   ```bash
   playwright install chromium
   ```

4. [ ] Check Python version
   ```bash
   python --version
   ```

5. [ ] Run quickstart verification
   ```bash
   python quickstart.py
   ```

### If Forms Aren't Found

1. [ ] Check screenshot (if using `--screenshots`)
   ```bash
   # Look for form_before_fill.png
   # Verify form is visible
   ```

2. [ ] Enable debugging
   ```bash
   LOG_LEVEL=DEBUG python cli.py single -url "..." -n "Test" -e "test@test.com"
   ```

3. [ ] Check HTML manually
   - Open URL in browser
   - Right-click → Inspect
   - Look for form tags and inputs

4. [ ] Try AI detection
   ```bash
   python cli.py single -url "..." -n "Test" -e "test@test.com" --ai
   ```

5. [ ] Check browser window
   - Set `HEADLESS=false`
   - Watch what the browser does

### If API Fails

1. [ ] Verify API key
   ```bash
   echo $OPENAI_API_KEY  # Linux/Mac
   echo %OPENAI_API_KEY% # Windows
   ```

2. [ ] Check key format
   - Should start with `sk-`
   - Should be 20+ characters
   - No extra spaces

3. [ ] Verify credits
   - Go to https://platform.openai.com/account/billing/overview
   - Check if balance > $0

4. [ ] Check API status
   - Go to https://status.openai.com
   - Verify APIs are operational

---

## ✅ Deployment Checklist (Production)

### Pre-Deployment

- [ ] All tests pass locally
- [ ] Configuration reviewed and optimized
- [ ] Error handling tested
- [ ] Rate limiting configured (3-5s min delay)
- [ ] Logging enabled and monitored
- [ ] Data backup strategy in place
- [ ] Ethics review completed

### Deployment

- [ ] Copy to production server
- [ ] Install dependencies in production environment
- [ ] Configure `.env` with production values
- [ ] Test with sample data
- [ ] Monitor first run closely
- [ ] Set up automated restarts
- [ ] Configure log rotation

### Post-Deployment

- [ ] Monitor success rates
- [ ] Check logs daily
- [ ] Archive results weekly
- [ ] Update URLs as needed
- [ ] Performance optimization based on metrics
- [ ] Regular security reviews

---

## ✅ Feature Verification Checklist

### Browser Automation
- [ ] Navigation works
- [ ] Fill input works
- [ ] Click button works
- [ ] Screenshots save
- [ ] Timeouts work
- [ ] Error recovery works

### Form Detection
- [ ] Heuristic detection works
- [ ] AI detection works (if API configured)
- [ ] Fallback works
- [ ] Confidence scoring works
- [ ] Field type classification works

### Form Filling
- [ ] Email field detected and filled
- [ ] Name field detected and filled
- [ ] Company field detected and filled (if present)
- [ ] Submit button found and clicked
- [ ] Success validation works

### Logging & Results
- [ ] Logs written to file
- [ ] Results appended to JSONL
- [ ] Timestamps recorded
- [ ] Error messages captured
- [ ] Summary statistics available

### Rate Limiting
- [ ] Delays respected between URLs
- [ ] No rapid-fire requests
- [ ] Configurable delays work

---

## ✅ Quick Verification Script

Run this to quickly verify everything:

```bash
# 1. Check Python
python --version

# 2. Check dependencies
python -c "import playwright; import openai; import dotenv; print('✓ All packages installed')"

# 3. Check Playwright
python -c "import asyncio; from playwright.async_api import async_playwright; print('✓ Playwright OK')" 

# 4. Check .env
[ -f .env ] && echo "✓ .env exists" || echo "✗ .env missing"

# 5. Check data files
[ -f data/subscribers.json ] && echo "✓ subscribers.json exists" || echo "✗ subscribers.json missing"
[ -f data/urls.json ] && echo "✓ urls.json exists" || echo "✗ urls.json missing"

# 6. Validate JSON
python -c "import json; json.load(open('data/subscribers.json')); print('✓ subscribers.json valid')"
python -c "import json; json.load(open('data/urls.json')); print('✓ urls.json valid')"

# 7. Show configuration
python cli.py config
```

---

## 🎯 Common Scenarios & Responses

### Scenario: First Time Setup
**Checklist**:
1. Install dependencies ✓
2. Configure API key ✓
3. Create example files ✓
4. Test with single URL ✓
5. Review results ✓

### Scenario: Production Deployment
**Checklist**:
1. Test locally ✓
2. Configure timeouts ✓
3. Set up logging ✓
4. Create startup script ✓
5. Monitor first run ✓
6. Set up automation ✓

### Scenario: Performance Issues
**Checklist**:
1. Profile current performance ✓
2. Adjust timeouts ✓
3. Use heuristics instead of AI ✓
4. Reduce batch size ✓
5. Monitor improvements ✓

### Scenario: Low Success Rate
**Checklist**:
1. Review failure logs ✓
2. Check form variations ✓
3. Test with screenshots ✓
4. Try AI detection ✓
5. Add custom heuristics ✓

---

## ✅ Sign-Off Checklist

Before considering the system ready:

- [ ] All installation steps completed
- [ ] Configuration verified
- [ ] Single URL test successful
- [ ] Batch processing tested
- [ ] Results verified
- [ ] Logging checked
- [ ] Documentation reviewed
- [ ] Error scenarios tested
- [ ] Rate limiting confirmed
- [ ] Ready for production

---

**Use this checklist to ensure your system is properly configured and ready for operation.**

Good luck! 🚀
