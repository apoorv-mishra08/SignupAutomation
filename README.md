# Newsletter Scraper - Complete Application

A production-grade, intelligent browser automation tool for subscribing to newsletters with dynamic form detection using AI and heuristics.

## 🎯 Features

### Intelligent Form Detection
- **AI-Powered Detection**: Uses OpenAI's vision capabilities to analyze forms
- **Heuristic Fallback**: Pattern-matching engine for when AI is unavailable
- **Multi-Strategy Approach**:
  - ID and name attribute analysis
  - Placeholder text matching
  - Label association detection
  - Confidence scoring

### Robust Browser Automation
- **Playwright Integration**: Modern, reliable browser automation
- **Error Resilience**: Automatic retries with exponential backoff
- **Rate Limiting**: Respectful delays between requests
- **Screenshot Capabilities**: Visual validation of form detection

### Production Features
- **Comprehensive Logging**: Detailed logs with both console and file output
- **Result Tracking**: JSON-based result logging for analysis
- **Batch Processing**: Handle multiple URLs and subscribers
- **Configuration Management**: Environment-based settings
- **Timeout Handling**: Configurable timeouts for all operations

## 📋 Architecture

### Components

1. **BrowserManager** (`browser_manager.py`)
   - Manages Playwright browser lifecycle
   - Handles page navigation and interactions
   - Screenshot capture and validation

2. **FormDetector** (`form_detector.py`)
   - AI-based field detection using OpenAI Vision
   - Heuristic-based fallback detection
   - Field type classification (email, name, company, submit)
   - Confidence scoring

3. **FormFiller** (`form_filler.py`)
   - Field matching with subscriber data
   - Form filling with error handling
   - Form submission and validation
   - Success indicator detection

4. **NewsletterScraper** (`main.py`)
   - Main orchestrator
   - Batch processing coordination
   - Result aggregation and reporting

### Data Flow

```
URL List → Navigate → Detect Form Fields → Fill Form → Submit → Validate
  ↓
Subscriber List (Name, Email, Company)
  ↓
Result Logging (JSON format)
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Playwright browsers installed
- OpenAI API key (for AI-based detection)

### Installation

1. **Clone/Setup Project**
```bash
cd newsletter_scraper
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
playwright install chromium
```

3. **Configure Environment**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

4. **Prepare Input Data**

Create `data/subscribers.json`:
```json
[
  {
    "name": "John Doe",
    "email": "john@example.com",
    "company": "Acme Corp"
  }
]
```

Create `data/urls.json`:
```json
[
  "https://newsletter.example.com/subscribe",
  "https://blog.example.com/signup"
]
```

5. **Run**
```bash
python main.py
```

## 🔧 Configuration

Environment variables in `.env`:

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-vision-preview

# Browser Settings
HEADLESS=true              # Run without GUI
TIMEOUT=30000              # Page timeout in ms
WAIT_FOR_LOAD=5000         # Initial page load wait

# Rate Limiting
MIN_DELAY_BETWEEN_REQUESTS=2  # Seconds between requests
MAX_RETRIES=3              # Retry attempts per field

# Logging
LOG_LEVEL=INFO             # DEBUG, INFO, WARNING, ERROR
```

## 🧠 Form Detection Strategies

### 1. AI-Based Detection (Recommended)
Uses OpenAI's GPT-4 Vision API to analyze HTML and screenshots:

```python
fields = await detector.detect_fields_with_ai(html_content, screenshot_path)
```

**Advantages:**
- Handles complex, dynamic forms
- Understands semantic context
- High accuracy across variations
- Visual confirmation with screenshots

**Cost:** ~$0.01 per image + tokens

### 2. Heuristic-Based Detection (Fallback)
Pattern matching and attribute analysis:

```python
fields = detector.detect_fields_heuristic(html_content)
```

**Strategies Used:**
- ID/Name attribute matching
- Placeholder text analysis
- Label associations
- Input type inference

**Advantages:**
- Zero cost
- No API dependency
- Fast processing
- Works offline

**Limitations:**
- May fail on non-standard forms
- Lower accuracy on dynamic content

## 📊 Output Files

### Results Log (`data/subscriptions.jsonl`)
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

### Logs (`logs/scraper.log`)
Detailed execution logs for debugging and monitoring

### Screenshots
- `form_before_fill.png`: Form state before filling
- `form_after_fill.png`: Form state after filling

## 🛡️ Error Handling

The system handles:
- Network timeouts
- Missing form elements
- JavaScript-rendered content
- Rate limiting and throttling
- Page redirects and navigation errors
- Invalid field detection

All errors are logged with:
- Timestamp
- Error message
- Attempted action
- Recovery strategy used

## 📈 Performance Tips

1. **Batch Size**: Process 5-10 URLs per session to avoid memory buildup
2. **Screenshots**: Disable for production (`take_screenshots=False`)
3. **AI Detection**: Use selectively on complex forms only
4. **Delays**: Increase `MIN_DELAY_BETWEEN_REQUESTS` to be more respectful
5. **Headless**: Enable for faster processing

## 🔐 Security & Ethics

✅ **Legitimate Use Cases:**
- Marketing analysis with explicit permission
- Testing your own forms
- Authorized research
- Internal tool development

❌ **Do Not Use For:**
- Unauthorized scraping
- Spam campaigns
- Privacy violations
- Terms of service violations

## 📝 Example Usage

### Single URL
```python
from form_filler import SubscriberData
from main import NewsletterScraper
from config import Config

scraper = NewsletterScraper(Config)
await scraper.browser.initialize()

subscriber = SubscriberData(
    name="John Doe",
    email="john@example.com",
    company="Acme"
)

result = await scraper.process_url(
    "https://example.com/subscribe",
    subscriber,
    use_ai_detection=True
)

print(f"Success: {result.success}")
await scraper.browser.close()
```

### Batch Processing
```python
urls = ["https://site1.com/subscribe", "https://site2.com/signup"]
subscribers = [
    {"name": "John", "email": "john@example.com", "company": "Acme"},
    {"name": "Jane", "email": "jane@example.com", "company": "Beta"}
]

results = await scraper.process_batch(urls, subscribers)
for result in results:
    print(f"{result.email}: {'✓' if result.success else '✗'}")
```

## 🐛 Debugging

Enable detailed logging:
```bash
LOG_LEVEL=DEBUG python main.py
```

Check logs:
```bash
tail -f logs/scraper.log
```

View results:
```bash
cat data/subscriptions.jsonl | python -m json.tool
```

## 🔄 Workflow

1. **Initialization**: Browser and API configuration
2. **Navigation**: Visit target URL with proper headers
3. **Detection**: Analyze HTML for form fields
4. **Filling**: Match fields to subscriber data
5. **Submission**: Submit form and wait for response
6. **Validation**: Verify successful subscription
7. **Logging**: Record results for analysis

## 📚 Advanced Features

### Custom Field Detection
Override detection heuristics:
```python
detector = FormDetector(api_key)
fields = detector.detect_fields_heuristic(html)
# Modify fields as needed
```

### Screenshots with AI Analysis
Combine visual and HTML analysis:
```python
await browser.take_screenshot("before.png")
fields = await detector.detect_fields_with_ai(html, "before.png")
```

### Custom Rate Limiting
```python
limiter = RateLimiter(min_delay_seconds=5)
await limiter.wait()
```

## 🤝 Contributing

To extend the system:
1. Add new detection strategies to `FormDetector`
2. Implement custom field types in `FieldType` enum
3. Add validation logic to `FormFiller.validate_submission()`
4. Extend `ResultLogger` for custom output formats

## 📞 Support

- Check `logs/scraper.log` for detailed error information
- Review results in `data/subscriptions.jsonl`
- Validate configuration in `.env`
- Ensure OpenAI API key has sufficient credits

## 📄 License

For internal use. Ensure compliance with applicable laws and terms of service.

---

**Version**: 1.0.0  
**Last Updated**: December 2024
