# Meta Ads Automation Integration Guide

## Overview
The newsletter scraper now includes full integration with **Meta Ads Library** and **MetaAdsAutomationEngine** for automated form filling and subscription processing.

## Key Features

### 1. **Meta Ads Library Integration**
- Automatically search Meta Ads Library for ads matching your criteria
- Extract landing page URLs from discovered ads
- Configurable search parameters (query, country, max ads)

### 2. **Smart Form Detection & Filling**
- AI-powered form field detection using OpenAI
- Fallback to heuristic-based detection
- Intelligent dropdown matching with multi-strategy approach
- Automatic popup/modal detection and dismissal

### 3. **Automated Submission & Validation**
- Intelligent form submission verification
- Success indicator detection
- Form state change tracking
- Screenshot capture (optional)

### 4. **Complete Automation Engine**
- End-to-end workflow: Search → Extract → Fill → Submit
- Progress callbacks for UI integration
- Comprehensive result reporting and export
- JSON result export for further analysis

## Architecture

### New Classes

#### `MetaAdsAutomationEngine`
Main automation orchestrator that:
- Searches Meta Ads Library using `MetaAdsScraper`
- Processes landing pages with `FormDetector`
- Fills and submits forms using `FormFiller`
- Tracks and exports results

```python
from form_filler import MetaAdsAutomationEngine, FormFiller
from form_detector import FormDetector
from browser_manager import BrowserManager

# Initialize
browser = BrowserManager()
await browser.initialize()

detector = FormDetector(api_key="sk-...", model="gpt-4o")
filler = FormFiller(browser, detector)
engine = MetaAdsAutomationEngine(browser, detector, filler)

# Run automation
result = await engine.run_full_automation(
    search_query="SaaS Newsletter",
    subscriber_data=subscriber,
    max_ads=10,
    take_screenshots=True
)
```

#### `MetaAdsAutomationResult`
Data class containing:
- `search_query`: The search term used
- `ads_found`: Number of ads discovered
- `urls_extracted`: Landing pages extracted
- `subscriptions_attempted`: Form submission attempts
- `subscriptions_successful`: Successful subscriptions
- `subscriptions_failed`: Failed attempts
- `results`: List of detailed subscription results

## Usage Examples

### Via GUI
1. Launch the GUI:
   ```bash
   python gui.py
   ```

2. Configure:
   - OpenAI API Key
   - 2Captcha API Key (optional)
   - Meta Ads search query (e.g., "SaaS", "B2B Newsletter")
   - Max ads to process
   - Subscriber details (name, email, company, phone)

3. Click "START AUTOMATION"

4. Monitor:
   - Real-time progress bar
   - Execution log with timestamps
   - Task completion status
   - Success/failure metrics

5. Export results to JSON

### Programmatic Usage

#### Basic Automation
```python
import asyncio
from form_filler import MetaAdsAutomationEngine, FormFiller
from form_detector import FormDetector
from browser_manager import BrowserManager
from form_filler import SubscriberData

async def main():
    # Setup
    browser = BrowserManager(headless=False)
    await browser.initialize()
    
    detector = FormDetector(api_key="sk-...", model="gpt-4o")
    filler = FormFiller(browser, detector)
    engine = MetaAdsAutomationEngine(browser, detector, filler)
    
    # Create subscriber
    subscriber = SubscriberData(
        name="John Doe",
        email="john@example.com",
        company="Acme Corp"
    )
    
    # Run automation
    result = await engine.run_full_automation(
        search_query="B2B SaaS Newsletter",
        subscriber_data=subscriber,
        max_ads=5,
        take_screenshots=False
    )
    
    # Print results
    print(f"Success Rate: {result.subscriptions_successful}/{result.subscriptions_attempted}")
    
    # Cleanup
    await browser.close()

asyncio.run(main())
```

#### With Progress Callback
```python
async def progress_update(message: str, progress: float):
    print(f"[{progress:.0f}%] {message}")

result = await engine.run_with_callback(
    search_query="Newsletter",
    subscriber_data=subscriber,
    progress_callback=progress_update,
    max_ads=10
)
```

#### Export Results
```python
# Automatic JSON export
engine.export_results("results.json")

# Manual result access
for sub_result in result.results:
    print(f"{sub_result['email']}: {sub_result['success']}")
    print(f"  URL: {sub_result['url']}")
    print(f"  Error: {sub_result.get('error')}")
```

## Configuration

### Environment Variables
```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
CAPTCHA_API_KEY=...
SEARCH_QUERY=SaaS Newsletter
MAX_ADS=5
HEADLESS=false
```

### GUI Settings
- **Headless Mode**: Run browser without UI
- **Export Results**: Save JSON/CSV reports
- **Save Screenshots**: Capture form states
- **Output Directory**: Where to save results

## Result Format

### JSON Export
```json
{
  "session_start": "2025-12-27T10:00:00",
  "session_end": "2025-12-27T10:15:00",
  "total_results": 5,
  "results": [
    {
      "url": "https://example.com/newsletter",
      "email": "john@example.com",
      "success": true,
      "form_fields_found": 3,
      "detection_method": "ai",
      "timestamp": "2025-12-27T10:02:00"
    },
    {
      "url": "https://another.com/signup",
      "email": "john@example.com",
      "success": false,
      "error": "No form fields detected",
      "timestamp": "2025-12-27T10:05:00"
    }
  ]
}
```

## Advanced Features

### Smart Dropdown Matching
The form filler includes intelligent dropdown selection:
1. **Exact Match**: Case-insensitive exact match
2. **Partial Match**: Option text contains search term
3. **Substring Match**: Search term contains option text
4. **Country Matching**: Special handling for country dropdowns

### Popup Detection & Closure
Automatically detects and closes:
- Modal dialogs
- Overlay popups
- Cookie consent banners
- Newsletter signup modals

### Form Submission Verification
Validates submission by checking:
1. URL change (page navigation)
2. Form count reduction
3. Success message appearance
4. Input field clearing
5. Confirmation number presence

## Performance Tips

1. **Adjust Max Ads**: Start with 5-10, increase if needed
2. **Use Headless Mode**: Faster processing
3. **Set Appropriate Timeouts**: 30 seconds default is good
4. **Rate Limiting**: Built-in 2-second delay between URLs
5. **Screenshot Toggle**: Disable for faster processing

## Troubleshooting

### No URLs Extracted
- Verify Meta Ads Library is accessible
- Check search query terms
- Try different country filters
- Increase max_ads parameter

### Form Detection Fails
- Ensure OpenAI API key is valid
- Check internet connectivity
- Verify form structure on page
- Enable screenshots to debug

### Submission Not Detected
- Check for JavaScript-based validation
- Look for success messages on page
- Verify form doesn't require CAPTCHA
- Check submission timeout

## Error Handling

The automation includes comprehensive error handling:
- **Navigation errors**: Logs and continues
- **Form detection failures**: Falls back to heuristics
- **Submission failures**: Continues with next URL
- **API errors**: Detailed error messages logged

All errors are captured in results export with timestamps.

## Next Steps

1. **Configure API Keys**: Set up OpenAI and 2Captcha
2. **Test Single URL**: Use demo.py to verify setup
3. **Run GUI**: Launch gui.py for full automation
4. **Monitor Results**: Check JSON export for detailed results
5. **Fine-tune**: Adjust parameters based on results

## Support

For issues or questions:
1. Check the Execution Log in GUI
2. Review exported JSON results
3. Check form screenshots (if enabled)
4. Verify API key configuration
5. Test with demo.py first

---

**Last Updated**: December 27, 2025
