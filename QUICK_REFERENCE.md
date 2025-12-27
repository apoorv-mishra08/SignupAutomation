# Meta Ads Automation - Quick Reference

## 🚀 Quick Start (3 Steps)

```bash
# 1. Set your OpenAI API key
export OPENAI_API_KEY=sk-...

# 2. Launch the GUI
python gui.py

# 3. Click "START AUTOMATION"
```

## 📋 GUI Workflow

1. **Configuration Tab**
   - Enter OpenAI API Key
   - Enter 2Captcha API Key (optional)
   - Set search query (e.g., "SaaS Newsletter")
   - Set max ads to process
   - Enter subscriber details

2. **Execution Tab**
   - Click "START AUTOMATION"
   - Monitor progress bar
   - Watch execution log
   - See task status

3. **Task Log Tab**
   - View all completed tasks
   - Check status and timing
   - See detailed results

4. **Settings Tab**
   - Toggle headless mode
   - Enable/disable screenshots
   - Set output directory

## 💻 Command Line Options

### Run GUI
```bash
python gui.py
```

### Run Test
```bash
python test_automation.py
```

### Interactive Menu
```bash
python quickstart.py
```

### Check Configuration
```bash
python quickstart.py
# Select option 3
```

## 🔧 Environment Variables

```env
# Required
OPENAI_API_KEY=sk-...

# Optional
OPENAI_MODEL=gpt-4o
CAPTCHA_API_KEY=...
SEARCH_QUERY=SaaS Newsletter
MAX_ADS=5
HEADLESS=false
```

## 📊 Output Format

Results are saved as JSON with:
- Search query and parameters
- URLs extracted
- Subscriptions attempted/successful
- Per-URL results with errors
- Success rate percentage

Example:
```json
{
  "search_query": "SaaS Newsletter",
  "urls_extracted": 5,
  "subscriptions_successful": 4,
  "subscriptions_failed": 1,
  "success_rate": 80.0,
  "results": [...]
}
```

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| No URLs found | Check search query, try different terms |
| Form detection fails | Enable screenshots, verify OpenAI key |
| API key error | Get key from platform.openai.com/api-keys |
| Browser won't start | Ensure Chrome/Chromium installed |
| Submission not detected | Check page has forms, enable screenshots |

## 📁 Key Files

- `gui.py` - Full graphical interface
- `form_filler.py` - Form filling logic & automation engine
- `form_detector.py` - AI form detection
- `meta_scraper.py` - Meta Ads Library search
- `test_automation.py` - Test script
- `quickstart.py` - Interactive menu
- `META_ADS_AUTOMATION_GUIDE.md` - Full documentation

## 🎯 Common Tasks

### Search Different Topics
```python
result = await engine.run_full_automation(
    search_query="B2B SaaS",  # Change this
    subscriber_data=subscriber,
    max_ads=10
)
```

### Add More Subscriber Fields
```python
subscriber = SubscriberData(
    name="John Doe",
    email="john@example.com",
    company="Acme Corp",
    phone="+1234567890",
    country="US"
)
```

### Enable Screenshots
```python
result = await engine.run_full_automation(
    search_query="...",
    subscriber_data=subscriber,
    take_screenshots=True  # Captures form states
)
```

### Run in Headless Mode
```python
browser = BrowserManager(headless=True)
```

## 📈 Performance Tips

1. **Headless Mode** = Faster processing
2. **Fewer Screenshots** = Better performance  
3. **Max Ads 5-10** = Good balance
4. **Timeout 30s** = Safe default
5. **Rate Limit 2s** = Avoids detection

## ✅ Verification Checklist

- [ ] Python 3.9+ installed
- [ ] Dependencies: `pip install -r requirements.txt`
- [ ] OpenAI API key set
- [ ] Playwright installed: `playwright install`
- [ ] Test script runs: `python test_automation.py`
- [ ] GUI launches: `python gui.py`

## 🔗 Resources

- OpenAI Keys: https://platform.openai.com/api-keys
- 2Captcha: https://2captcha.com/api
- Meta Ads Library: https://facebook.com/ads/library
- Playwright: https://playwright.dev

## 📞 Need Help?

1. Check `META_ADS_AUTOMATION_GUIDE.md` for detailed info
2. Run `python test_automation.py` to verify setup
3. Check execution logs in GUI for errors
4. Enable screenshots to debug form issues
5. Review exported JSON for detailed results

---

**Pro Tip**: Start with `python quickstart.py` to get an interactive guide!
