# Technical Reference & API Documentation

## Table of Contents
1. [BrowserManager API](#browsermanager-api)
2. [FormDetector API](#formdetector-api)
3. [FormFiller API](#formfiller-api)
4. [Configuration API](#configuration-api)
5. [Data Models](#data-models)
6. [Utility Functions](#utility-functions)
7. [Error Handling](#error-handling)

---

## BrowserManager API

Handles all browser automation using Playwright.

### Class: BrowserManager

```python
from browser_manager import BrowserManager

browser = BrowserManager(headless=True, timeout=30000)
```

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `headless` | bool | Run without GUI |
| `timeout` | int | Page timeout in milliseconds |
| `browser` | Browser | Playwright browser instance |
| `page` | Page | Current page object |

### Methods

#### `async initialize() -> Page`

Initialize browser and return a page object.

```python
page = await browser.initialize()
```

**Returns**: Page object ready for navigation

**Raises**: Exception if browser launch fails

---

#### `async navigate_to(url: str, wait_until: str = "networkidle") -> bool`

Navigate to a URL with timeout handling.

```python
success = await browser.navigate_to("https://example.com")
if success:
    print("Page loaded successfully")
```

**Parameters**:
- `url`: URL to navigate to
- `wait_until`: Wait condition ("networkidle", "load", "domcontentloaded")

**Returns**: True if successful, False otherwise

**Logs**: Navigation events and errors

---

#### `async fill_input(selector: str, value: str, timeout: int = 5000) -> bool`

Fill an input field with a value.

```python
success = await browser.fill_input("#email", "user@example.com")
```

**Parameters**:
- `selector`: CSS selector for input element
- `value`: Value to fill
- `timeout`: Max wait time in milliseconds

**Returns**: True if successful, False otherwise

**Error Handling**: Logs warning if element not found

---

#### `async click_element(selector: str, timeout: int = 5000) -> bool`

Click an element on the page.

```python
success = await browser.click_element("button[type='submit']")
```

**Parameters**:
- `selector`: CSS selector for element
- `timeout`: Max wait time in milliseconds

**Returns**: True if successful, False otherwise

---

#### `async wait_for_selector(selector: str, timeout: int = 5000) -> bool`

Wait for an element to appear on page.

```python
if await browser.wait_for_selector("#success-message"):
    print("Success message appeared")
```

**Parameters**:
- `selector`: CSS selector to wait for
- `timeout`: Max wait time in milliseconds

**Returns**: True if element appeared, False if timeout

---

#### `async get_page_html() -> str`

Get the HTML content of current page.

```python
html = await browser.get_page_html()
if "thank you" in html.lower():
    print("Found success indicator")
```

**Returns**: HTML content as string

---

#### `async take_screenshot(filepath: str) -> bool`

Take a screenshot of current page.

```python
success = await browser.take_screenshot("form_before_fill.png")
```

**Parameters**:
- `filepath`: Path to save screenshot

**Returns**: True if successful, False otherwise

---

#### `async evaluate_js(script: str) -> any`

Execute JavaScript in page context.

```python
result = await browser.evaluate_js("document.title")
print(f"Page title: {result}")
```

**Parameters**:
- `script`: JavaScript code to execute

**Returns**: Result of JavaScript execution

---

#### `async close()`

Close browser and cleanup resources.

```python
await browser.close()
```

**Note**: Always call in finally block to ensure cleanup

---

## FormDetector API

Detects form fields using AI and heuristics.

### Class: FormDetector

```python
from form_detector import FormDetector

detector = FormDetector(api_key="sk-...", model="gpt-4-vision-preview")
```

### Methods

#### `async detect_fields_with_ai(html_content: str, screenshot_path: str = None) -> List[FormField]`

Detect form fields using OpenAI Vision API.

```python
fields = await detector.detect_fields_with_ai(html, "screenshot.png")
for field in fields:
    print(f"Found {field.field_type.value} field: {field.selector}")
```

**Parameters**:
- `html_content`: HTML to analyze
- `screenshot_path`: Optional screenshot for visual analysis

**Returns**: List of FormField objects

**Notes**:
- Requires OPENAI_API_KEY
- Takes 2-3 seconds per form
- Provides confidence scores

---

#### `detect_fields_heuristic(html_content: str) -> List[FormField]`

Detect form fields using pattern matching.

```python
fields = detector.detect_fields_heuristic(html)
```

**Parameters**:
- `html_content`: HTML to analyze

**Returns**: List of FormField objects

**Advantages**:
- No API required
- Very fast (< 100ms)
- Works offline

---

### Data Class: FormField

Represents a detected form field.

```python
@dataclass
class FormField:
    field_type: FieldType          # email, name, company, submit
    selector: str                  # CSS selector
    confidence: float              # 0.0 - 1.0
    detection_method: str          # "ai" or "heuristic"
    label: Optional[str] = None    # Visible label text
    placeholder: Optional[str] = None  # Placeholder text
```

**Field Type Enumeration**:

```python
from form_detector import FieldType

FieldType.EMAIL      # Email input field
FieldType.NAME       # Name input field
FieldType.COMPANY    # Company input field
FieldType.SUBMIT     # Submit button
FieldType.OTHER      # Unknown field type
```

---

## FormFiller API

Fills and submits forms with subscriber data.

### Class: FormFiller

```python
from form_filler import FormFiller, SubscriberData

filler = FormFiller(browser, detector)
```

### Data Class: SubscriberData

```python
@dataclass
class SubscriberData:
    name: str                      # Subscriber name
    email: str                     # Email address
    company: Optional[str] = None  # Company name
    phone: Optional[str] = None    # Phone number (optional)
```

**Example**:
```python
subscriber = SubscriberData(
    name="John Doe",
    email="john@example.com",
    company="Acme Corp"
)
```

### Methods

#### `async fill_and_submit(fields: List[FormField], subscriber_data: SubscriberData, take_screenshot_before: bool = False, take_screenshot_after: bool = False) -> bool`

Fill form fields and submit.

```python
success = await filler.fill_and_submit(
    fields=detected_fields,
    subscriber_data=subscriber,
    take_screenshot_before=True,
    take_screenshot_after=True
)
```

**Parameters**:
- `fields`: List of FormField objects from detector
- `subscriber_data`: SubscriberData with information
- `take_screenshot_before`: Save screenshot before filling
- `take_screenshot_after`: Save screenshot after filling

**Returns**: True if form submitted, False otherwise

**Process**:
1. Takes optional before screenshot
2. Fills each field with retries
3. Waits for form validation
4. Clicks submit button
5. Takes optional after screenshot
6. Returns success status

---

#### `async validate_submission() -> bool`

Verify form was submitted successfully.

```python
if await filler.validate_submission():
    print("Subscription confirmed!")
```

**Returns**: True if success indicators found, False otherwise

**Checks For**:
- "thank you"
- "success"
- "confirmed"
- "subscribed"
- "check your email"

---

## Configuration API

### Class: Config

```python
from config import Config

# Access configuration
print(Config.OPENAI_API_KEY)
print(Config.HEADLESS)
```

### Configuration Variables

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `OPENAI_API_KEY` | str | "" | API key for OpenAI |
| `OPENAI_MODEL` | str | "gpt-4-vision-preview" | Model to use |
| `HEADLESS` | bool | true | Run browser without GUI |
| `TIMEOUT` | int | 30000 | Page timeout (ms) |
| `WAIT_FOR_LOAD` | int | 5000 | Page load wait (ms) |
| `MIN_DELAY_BETWEEN_REQUESTS` | int | 2 | Delay between URLs (sec) |
| `MAX_RETRIES` | int | 3 | Retry attempts |
| `LOG_LEVEL` | str | "INFO" | Logging verbosity |
| `LOG_DIR` | Path | "logs" | Log directory |

### Methods

#### `Config.validate() -> bool`

Validate critical configuration.

```python
if Config.validate():
    print("Configuration is valid")
```

**Checks**:
- API key is set (warning if not)
- All required values exist

---

#### `Config.to_dict() -> dict`

Export configuration as dictionary.

```python
config_dict = Config.to_dict()
for key, value in config_dict.items():
    print(f"{key}: {value}")
```

---

#### `setup_logging(level: str = "INFO") -> logger`

Configure logging with file and console output.

```python
from config import setup_logging

logger = setup_logging("DEBUG")
logger.info("Application started")
```

**Log Files**: `logs/scraper.log`

---

## Data Models

### SubscriptionResult

```python
@dataclass
class SubscriptionResult:
    url: str                       # Target URL
    email: str                     # Subscriber email
    success: bool                  # Was subscription successful
    error_message: Optional[str]   # Error details if failed
    timestamp: Optional[str]       # ISO format timestamp
    detection_method: Optional[str] # "ai" or "heuristic"
    form_fields_found: int         # Number of fields detected
```

**Example**:
```python
{
    "url": "https://example.com/subscribe",
    "email": "john@example.com",
    "success": True,
    "error_message": None,
    "timestamp": "2024-12-24T10:30:45.123456",
    "detection_method": "ai",
    "form_fields_found": 3
}
```

---

## Utility Functions

### RateLimiter

```python
from utils import RateLimiter

limiter = RateLimiter(min_delay_seconds=2.0)

# Before making a request
await limiter.wait()
# Now make request
```

**Methods**:

#### `async wait()`

Wait if necessary to maintain minimum delay.

---

### ResultLogger

```python
from utils import ResultLogger

logger = ResultLogger(output_dir=Path("data"))
logger.add_result(subscription_result)
```

**Methods**:

#### `add_result(result: SubscriptionResult)`

Add result to log.

```python
logger.add_result(result)
```

---

#### `get_summary() -> dict`

Get summary statistics.

```python
summary = logger.get_summary()
print(f"Success rate: {summary['success_rate']:.1f}%")
```

**Returns**:
```python
{
    "total_attempts": 10,
    "successful": 8,
    "failed": 2,
    "success_rate": 80.0
}
```

---

### Data Loading

#### `load_subscriber_list(filepath: Path) -> List[dict]`

Load subscribers from JSON file.

```python
from utils import load_subscriber_list

subscribers = load_subscriber_list(Path("data/subscribers.json"))
```

**File Format**:
```json
[
  {
    "name": "John Doe",
    "email": "john@example.com",
    "company": "Acme Corp"
  }
]
```

---

#### `load_url_list(filepath: Path) -> List[str]`

Load URLs from file.

```python
from utils import load_url_list

urls = load_url_list(Path("data/urls.json"))
```

**Supported Formats**:
- JSON array: `["url1", "url2"]`
- Newline separated: `url1\nurl2`

---

#### `validate_email(email: str) -> bool`

Validate email format.

```python
from utils import validate_email

if validate_email("user@example.com"):
    print("Valid email")
```

---

#### `create_example_files(base_path: Path = Path("data"))`

Create example data files.

```python
from utils import create_example_files

create_example_files()
```

Creates:
- `data/subscribers.json`
- `data/urls.json`

---

## Error Handling

### Exception Handling Strategy

```python
try:
    # Operation
    success = await browser.navigate_to(url)
except Exception as e:
    # Log with context
    logger.error(f"Operation failed: {str(e)}")
    # Continue or return
    return False
finally:
    # Cleanup
    await browser.close()
```

### Common Exceptions

#### TimeoutError
- Raised when operations exceed timeout
- Handle by: Increasing timeout or skipping URL

#### ConnectionError
- Raised when network fails
- Handle by: Retry or skip URL

#### ElementNotFound
- Raised when selector doesn't match
- Handle by: Try fallback selector or skip

### Logging Errors

```python
# Error (highest severity)
logger.error("Critical issue")

# Warning
logger.warning("Minor issue")

# Info
logger.info("Normal operation")

# Debug (lowest severity)
logger.debug("Detailed information")
```

---

## Complete Example

```python
import asyncio
from pathlib import Path
from config import Config, logger
from browser_manager import BrowserManager
from form_detector import FormDetector
from form_filler import FormFiller, SubscriberData
from utils import load_url_list, load_subscriber_list

async def main():
    # Initialize components
    Config.validate()
    
    browser = BrowserManager(
        headless=Config.HEADLESS,
        timeout=Config.TIMEOUT
    )
    
    detector = FormDetector(
        api_key=Config.OPENAI_API_KEY,
        model=Config.OPENAI_MODEL
    )
    
    filler = FormFiller(browser, detector)
    
    try:
        # Initialize browser
        await browser.initialize()
        
        # Load data
        urls = load_url_list(Path("data/urls.json"))
        subscribers = load_subscriber_list(Path("data/subscribers.json"))
        
        # Process first URL and subscriber
        url = urls[0]
        subscriber_dict = subscribers[0]
        
        subscriber = SubscriberData(
            name=subscriber_dict["name"],
            email=subscriber_dict["email"],
            company=subscriber_dict.get("company")
        )
        
        # Navigate
        if not await browser.navigate_to(url):
            logger.error(f"Failed to navigate to {url}")
            return False
        
        # Detect fields
        html = await browser.get_page_html()
        fields = detector.detect_fields_heuristic(html)
        
        if not fields:
            logger.error("No form fields detected")
            return False
        
        logger.info(f"Detected {len(fields)} fields")
        
        # Fill and submit
        success = await filler.fill_and_submit(fields, subscriber)
        
        if success:
            logger.info("✓ Form submitted successfully")
        else:
            logger.warning("✗ Form submission failed")
        
        return success
    
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return False
    
    finally:
        await browser.close()

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
```

---

## Performance Characteristics

### Time Complexity

| Operation | Time | Notes |
|-----------|------|-------|
| Navigate to URL | 2-5s | Depends on site |
| Heuristic detection | 50-100ms | Local analysis |
| AI detection | 2-3s | API call + analysis |
| Fill form (3 fields) | 500-1000ms | With waits |
| Submit and validate | 1-2s | Depends on site |

### Memory Usage

| Component | Memory |
|-----------|--------|
| Browser instance | ~100MB |
| HTML parsing | ~10MB |
| Form detector | ~20MB |
| Result buffer | ~1MB per 1000 results |

### API Costs

| Method | Cost per Form |
|--------|---------------|
| Heuristic | Free |
| AI Vision | ~$0.01-0.05 |
| Estimated for 100 forms | $1-5 |

---

## Troubleshooting Reference

| Issue | Solution |
|-------|----------|
| Timeout | Increase `TIMEOUT` in config |
| No fields found | Use `--ai` flag or check HTML |
| Browser not found | Run `playwright install chromium` |
| API key error | Check `.env` file and OPENAI_API_KEY |
| Slow processing | Reduce `WAIT_FOR_LOAD` or use heuristics |
| Memory leak | Process in batches with cleanup |

---

## Version History

- **1.0.0** (Dec 2024) - Initial release
  - AI-based form detection
  - Heuristic fallback
  - Batch processing
  - Comprehensive logging
  - CLI interface

---

**Last Updated**: December 2024
