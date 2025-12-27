"""
Form filling logic with intelligent field matching and error handling.
Matches detected fields with user data and handles submission.
Includes smart dropdown detection and selection handling.
Integrated with Meta Ads Library for automated scraping and subscription.
"""
import logging
import asyncio
import re
import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

from form_detector import FormField, FieldType, FormDetector
from browser_manager import BrowserManager
from meta_scraper import MetaAdsScraper

logger = logging.getLogger("newsletter_scraper")


@dataclass
class SubscriberData:
    """Subscriber information to fill into form"""
    name: str
    email: str
    company: Optional[str] = None
    phone: Optional[str] = None
    country: Optional[str] = None


class FormFiller:
    """Handles form filling with detected fields"""
    
    def __init__(self, browser: BrowserManager, form_detector: FormDetector):
        self.browser = browser
        self.form_detector = form_detector
    
    async def fill_and_submit(
        self,
        fields: List[FormField],
        subscriber_data: SubscriberData,
        take_screenshot_before: bool = False,
        take_screenshot_after: bool = False
    ) -> bool:
        """
        Fill detected form fields with subscriber data and submit.
        
        Args:
            fields: List of detected FormField objects
            subscriber_data: Subscriber information to fill
            take_screenshot_before: Take screenshot before filling
            take_screenshot_after: Take screenshot after filling
        
        Returns:
            True if form was successfully submitted, False otherwise
        """
        
        if not fields:
            logger.error("No form fields detected")
            return False
        
        try:
            # First, handle any pop-ups that might be blocking the form
            await self._close_blocking_popups()
            
            # Take screenshot before filling
            if take_screenshot_before:
                await self.browser.take_screenshot("form_before_fill.png")
            
            # Separate fields by type
            field_map = self._map_fields_by_type(fields)
            
            # Fill non-submit fields
            filled_count = 0
            
            if FieldType.EMAIL in field_map:
                if await self._smart_fill_field(field_map[FieldType.EMAIL], subscriber_data.email):
                    filled_count += 1
            
            if FieldType.NAME in field_map:
                if await self._smart_fill_field(field_map[FieldType.NAME], subscriber_data.name):
                    filled_count += 1
            
            if FieldType.COMPANY in field_map and subscriber_data.company:
                if await self._smart_fill_field(field_map[FieldType.COMPANY], subscriber_data.company):
                    filled_count += 1
            
            if FieldType.PHONE in field_map and subscriber_data.phone:
                if await self._smart_fill_field(field_map[FieldType.PHONE], subscriber_data.phone):
                    filled_count += 1
            
            if FieldType.COUNTRY in field_map and subscriber_data.country:
                if await self._smart_fill_field(field_map[FieldType.COUNTRY], subscriber_data.country):
                    filled_count += 1
            
            logger.info(f"Successfully filled {filled_count} fields")
            
            # Take screenshot after filling
            if take_screenshot_after:
                await self.browser.take_screenshot("form_after_fill.png")
            
            # Wait for any form validations
            await asyncio.sleep(1)
            
            # Click submit button
            if FieldType.SUBMIT in field_map:
                return await self._submit_form(field_map[FieldType.SUBMIT])
            else:
                logger.warning("No submit button detected")
                return False
        
        except Exception as e:
            logger.error(f"Error filling form: {str(e)}")
            return False
    
    async def _close_blocking_popups(self) -> None:
        """
        Detect and close pop-ups, modals, and overlays blocking the form.
        Intelligently finds close buttons and dismisses them.
        """
        
        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                # Check if there's a visible modal/popup/overlay blocking the page
                has_popup = await self.browser.page.evaluate("""
                    () => {
                        const overlays = document.querySelectorAll(
                            '[role="dialog"], .modal, .popup, .overlay, .lightbox, ' +
                            '[class*="modal"], [class*="popup"], [class*="overlay"], ' +
                            '[id*="modal"], [id*="popup"], [id*="overlay"]'
                        );
                        
                        for (const el of overlays) {
                            const style = window.getComputedStyle(el);
                            if (style.display !== 'none' && style.visibility !== 'hidden') {
                                return true;
                            }
                        }
                        return false;
                    }
                """)
                
                if not has_popup:
                    logger.info("No blocking pop-ups detected")
                    return
                
                logger.warning(f"Blocking pop-up detected (attempt {attempt + 1}/{max_attempts})")
                
                # Try to find and click close button
                close_button_found = await self._find_and_click_close_button()
                
                if close_button_found:
                    # Wait for popup to disappear
                    await asyncio.sleep(1)
                    continue
                
                # Try pressing Escape key as fallback
                await self.browser.page.press("Escape")
                await asyncio.sleep(0.5)
                
            except Exception as e:
                logger.debug(f"Error closing popup on attempt {attempt + 1}: {str(e)}")
                await asyncio.sleep(0.3)
        
        logger.info("Pop-up dismissal complete")
    
    async def _find_and_click_close_button(self) -> bool:
        """
        Find and click a close button for the modal/popup.
        Tries multiple common close button selectors.
        """
        
        close_selectors = [
            # Common close button patterns
            'button[aria-label*="close" i]',
            'button[aria-label*="dismiss" i]',
            'button[title*="close" i]',
            'button[title*="dismiss" i]',
            '[role="button"][aria-label*="close" i]',
            '[role="button"][aria-label*="dismiss" i]',
            # X button patterns
            '.close',
            '.btn-close',
            '.modal-close',
            '.popup-close',
            '[class*="close-btn"]',
            '[class*="closeBtn"]',
            '[class*="close-button"]',
            # Icon buttons
            'button svg[data-name*="close" i]',
            'button svg[data-name*="x" i]',
            # Direct X symbol
            'button:has(svg)',
            # Common button IDs
            '#close',
            '#closeModal',
            '#closepopup',
            # Links that close
            'a[href="#close"]',
            'a.close',
        ]
        
        for selector in close_selectors:
            try:
                # Check if element exists and is visible
                is_visible = await self.browser.page.evaluate(f"""
                    () => {{
                        const el = document.querySelector('{selector}');
                        if (!el) return false;
                        const style = window.getComputedStyle(el);
                        return style.display !== 'none' && style.visibility !== 'hidden';
                    }}
                """)
                
                if is_visible:
                    logger.info(f"Found close button with selector: {selector}")
                    await self.browser.page.click(selector, timeout=3000)
                    await asyncio.sleep(0.5)
                    return True
            
            except Exception as e:
                logger.debug(f"Close selector '{selector}' failed: {str(e)}")
                continue
        
        logger.warning("No close button found using standard selectors")
        return False
    
    async def _smart_fill_field(self, field: FormField, value: str) -> bool:
        """
        Intelligently fill a field - detects if it's a dropdown and handles accordingly.
        Falls back to text input if not a dropdown.
        """
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Wait for field to be visible
                if not await self.browser.wait_for_selector(field.selector, timeout=5000):
                    continue
                
                # Check if it's a SELECT element (dropdown)
                is_dropdown = await self.browser.page.evaluate(
                    f"document.querySelector('{field.selector}')?.tagName === 'SELECT'"
                )
                
                if is_dropdown:
                    # Handle as dropdown
                    logger.info(f"Detected dropdown field for {field.field_type.value}: {field.selector}")
                    if await self._fill_dropdown(field, value):
                        logger.info(f"Filled {field.field_type.value} dropdown with smart matching")
                        return True
                else:
                    # Handle as text input
                    if await self.browser.fill_input(field.selector, value):
                        logger.info(f"Filled {field.field_type.value} field (confidence: {field.confidence:.2f})")
                        return True
                
                # Retry with slight delay
                if attempt < max_retries - 1:
                    await asyncio.sleep(0.5)
            
            except Exception as e:
                logger.debug(f"Attempt {attempt + 1}/{max_retries} failed for {field.selector}: {str(e)}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(0.5)
        
        logger.warning(f"Failed to fill field {field.selector} after {max_retries} attempts")
        return False
    
    async def _fill_field(self, field: FormField, value: str) -> bool:
        """Fill a single form field with retries (deprecated - use _smart_fill_field)"""
        return await self._smart_fill_field(field, value)
    
    async def _fill_dropdown(self, field: FormField, value: str) -> bool:
        """
        Intelligently fill a dropdown by matching the value with available options.
        Tries exact match, then partial match, then substring match.
        """
        
        try:
            selector = field.selector
            
            # Get all option values and labels
            options = await self.browser.page.evaluate(f"""
                Array.from(document.querySelector('{selector}').options || [])
                    .map(opt => ({{
                        value: opt.value,
                        text: opt.textContent.trim(),
                        label: (opt.label || opt.textContent).trim()
                    }}))
            """)
            
            if not options:
                logger.warning(f"No options found in dropdown {selector}")
                return False
            
            logger.info(f"Dropdown has {len(options)} options: {[opt['text'] for opt in options]}")
            
            # Try to match the value
            matched_value = await self._match_dropdown_option(value, options)
            
            if matched_value:
                # Select the option
                await self.browser.page.select_option(selector, matched_value)
                await asyncio.sleep(0.3)
                logger.info(f"Selected dropdown option: {matched_value}")
                return True
            else:
                logger.warning(f"No matching option found for value: {value}")
                return False
        
        except Exception as e:
            logger.error(f"Error filling dropdown {field.selector}: {str(e)}")
            return False
    
    async def _match_dropdown_option(self, search_value: str, options: List[Dict]) -> Optional[str]:
        """
        Intelligently match a search value against dropdown options.
        Priority:
        1. Exact match (case-insensitive)
        2. Partial match (contains search term)
        3. Substring match (value contains option)
        4. For countries: match country name or code
        """
        
        search_lower = search_value.lower().strip()
        
        # Exact match
        for opt in options:
            if opt['value'].lower() == search_lower or opt['text'].lower() == search_lower:
                logger.info(f"Exact match found: {opt['value']}")
                return opt['value']
        
        # Partial match - option text contains search value
        for opt in options:
            opt_text_lower = opt['text'].lower()
            if search_lower in opt_text_lower:
                logger.info(f"Partial match found: {opt['value']} (text: {opt['text']})")
                return opt['value']
        
        # Substring match - search value contains option text
        for opt in options:
            opt_text_lower = opt['text'].lower()
            if opt_text_lower in search_lower and len(opt_text_lower) > 2:
                logger.info(f"Substring match found: {opt['value']} (text: {opt['text']})")
                return opt['value']
        
        # Special handling for countries
        country_match = await self._match_country_option(search_lower, options)
        if country_match:
            logger.info(f"Country match found: {country_match['value']} (text: {country_match['text']})")
            return country_match['value']
        
        logger.warning(f"No match found for '{search_value}'")
        return None
    
    async def _match_country_option(self, search_value: str, options: List[Dict]) -> Optional[Dict]:
        """
        Special country matching logic.
        Handles country names, codes, aliases.
        """
        
        # Common country name variations
        country_aliases = {
            'us': ['united states', 'usa', 'america'],
            'uk': ['united kingdom', 'great britain'],
            'ca': ['canada'],
            'au': ['australia'],
            'de': ['germany', 'deutschland'],
            'fr': ['france'],
            'it': ['italy'],
            'es': ['spain'],
            'nl': ['netherlands'],
            'se': ['sweden'],
            'ch': ['switzerland'],
            'cn': ['china', 'mainland china'],
            'jp': ['japan'],
            'in': ['india'],
            'br': ['brazil'],
            'mx': ['mexico'],
        }
        
        # Try to match by alias
        for code, aliases in country_aliases.items():
            if search_value in aliases or code in search_value:
                for opt in options:
                    opt_lower = opt['text'].lower()
                    for alias in aliases:
                        if alias in opt_lower:
                            return opt
        
        return None
    
    async def _submit_form(self, submit_field: FormField) -> bool:
        """
        Submit the form with robust validation.
        Tracks actual submission and verifies it really happened.
        """
        
        try:
            logger.info("Attempting to submit form")
            
            # Capture state before submission
            url_before = self.browser.page.url
            form_count_before = await self.browser.page.evaluate("""
                () => document.querySelectorAll('form').length
            """)
            
            # Click submit button
            if not await self.browser.click_element(submit_field.selector, timeout=5000):
                logger.error(f"Failed to click submit button: {submit_field.selector}")
                return False
            
            logger.info("Submit button clicked, waiting for form processing...")
            
            # Wait and check for actual state changes
            await asyncio.sleep(2)
            
            # Verify submission actually happened
            submission_valid = await self._verify_form_submission(
                url_before, form_count_before
            )
            
            if submission_valid:
                logger.info("Form submission VERIFIED - actual changes detected")
                return True
            else:
                logger.warning("Form submission UNVERIFIED - no state changes detected")
                return False
        
        except Exception as e:
            logger.error(f"Error submitting form: {str(e)}")
            return False
    
    async def _verify_form_submission(self, url_before: str, form_count_before: int) -> bool:
        """
        Verify that form submission actually happened.
        Checks multiple indicators:
        1. URL changed
        2. Form disappeared/reset
        3. Page HTML changed significantly
        4. Success indicators appeared
        """
        
        try:
            url_after = self.browser.page.url
            form_count_after = await self.browser.page.evaluate("""
                () => document.querySelectorAll('form').length
            """)
            
            # Check 1: URL changed (page navigated)
            if url_after != url_before:
                logger.info(f"URL changed: {url_before} → {url_after}")
                return True
            
            # Check 2: Form disappeared or was reset
            if form_count_after < form_count_before:
                logger.info(f"Forms reduced from {form_count_before} to {form_count_after}")
                return True
            
            # Check 3: Success message appeared
            html = await self.browser.get_page_html()
            success_valid = await self._check_success_indicators(html)
            if success_valid:
                return True
            
            # Check 4: Form input values were cleared/reset
            form_reset = await self.browser.page.evaluate("""
                () => {
                    const inputs = document.querySelectorAll('input, textarea');
                    let allEmpty = true;
                    for (const inp of inputs) {
                        if (inp.value && inp.value.trim().length > 0) {
                            if (!inp.classList.contains('read-only') && 
                                !inp.classList.contains('readonly')) {
                                allEmpty = false;
                                break;
                            }
                        }
                    }
                    return allEmpty;
                }
            """)
            
            if form_reset:
                logger.info("Form inputs cleared - likely submitted successfully")
                return True
            
            # Check 5: Look for confirmation/reference number
            confirmation_found = await self.browser.page.evaluate("""
                () => {
                    const html = document.documentElement.outerHTML;
                    const confirmPatterns = [
                        /confirmation[^a-z]/i,
                        /reference[^a-z]/i,
                        /ticket[^a-z]/i,
                        /confirmation code/i,
                        /order[^a-z]/i,
                    ];
                    return confirmPatterns.some(p => p.test(html));
                }
            """)
            
            if confirmation_found:
                logger.info("Confirmation/reference found on page")
                return True
            
            logger.warning("Could not verify form submission - no state changes detected")
            return False
        
        except Exception as e:
            logger.error(f"Error verifying submission: {str(e)}")
            return False
    
    async def _check_success_indicators(self, html: str) -> bool:
        """
        Check for success indicators with confidence scoring.
        Looks for actual confirmation patterns, not just any success text.
        """
        
        # Strong indicators (actual subscription acknowledgment)
        strong_indicators = [
            r"verify your email",
            r"check your email",
            r"confirmation\s+(?:email|link)",
            r"subscription\s+confirmed",
            r"thank you for subscribing",
            r"you are now subscribed",
            r"welcome to.*newsletter",
        ]
        
        # Medium indicators (likely success)
        medium_indicators = [
            r"thank you",
            r"success",
            r"confirmed",
            r"subscribed",
            r"welcome",
        ]
        
        # Weak indicators (could be misleading)
        weak_indicators = [
            r"done",
            r"submitted",
        ]
        
        html_lower = html.lower()
        
        # Check strong indicators first
        for pattern in strong_indicators:
            if self._regex_search(pattern, html_lower):
                logger.info(f"Strong success indicator found: '{pattern}'")
                return True
        
        # Check medium indicators
        medium_count = 0
        for pattern in medium_indicators:
            if self._regex_search(pattern, html_lower):
                medium_count += 1
        
        if medium_count >= 2:
            logger.info(f"Multiple medium indicators found ({medium_count})")
            return True
        
        # Single medium indicator is weak
        if medium_count == 1:
            logger.warning("Only single medium indicator found - inconclusive")
            return False
        
        logger.warning("No success indicators found")
        return False
    
    def _regex_search(self, pattern: str, text: str) -> bool:
        """Helper to search with regex"""
        import re
        try:
            return bool(re.search(pattern, text, re.IGNORECASE))
        except:
            return pattern.lower() in text
    
    def _map_fields_by_type(self, fields: List[FormField]) -> Dict[FieldType, FormField]:
        """
        Map fields by type, selecting highest confidence for each type.
        """
        field_map = {}
        
        for field in fields:
            if field.field_type not in field_map:
                field_map[field.field_type] = field
            else:
                # Keep the field with higher confidence
                if field.confidence > field_map[field.field_type].confidence:
                    field_map[field.field_type] = field
        
        return field_map
    
    async def validate_submission(self) -> bool:
        """
        DEPRECATED - Use _verify_form_submission instead.
        Kept for backward compatibility.
        """
        logger.warning("validate_submission() is deprecated - submission already verified during submit")
        return False


@dataclass
class MetaAdsAutomationResult:
    """Result of a Meta Ads automation session"""
    search_query: str
    ads_found: int
    urls_extracted: int
    subscriptions_attempted: int
    subscriptions_successful: int
    subscriptions_failed: int
    timestamp: str
    results: List[Dict] = None


class MetaAdsAutomationEngine:
    """
    Complete automation engine using Meta Ads Library.
    Searches for ads, extracts landing pages, and automates subscriptions.
    """
    
    def __init__(
        self, 
        browser: BrowserManager, 
        form_detector: FormDetector,
        form_filler: 'FormFiller'
    ):
        self.browser = browser
        self.meta_scraper = MetaAdsScraper(browser)
        self.form_detector = form_detector
        self.form_filler = form_filler
        self.results: List[Dict] = []
        self.session_start = datetime.now()
        
    async def run_full_automation(
        self,
        search_query: str,
        subscriber_data: SubscriberData,
        country: str = "ALL",
        max_ads: int = 10,
        take_screenshots: bool = False,
        skip_urls: Optional[List[str]] = None
    ) -> MetaAdsAutomationResult:
        """
        Execute complete automation: search Meta Ads → extract URLs → subscribe.
        
        Args:
            search_query: Search term for Meta Ads Library (e.g., "SaaS", "newsletter")
            subscriber_data: Subscriber information to use for all subscriptions
            country: Country filter for ads (default ALL)
            max_ads: Maximum number of ads to process
            take_screenshots: Whether to save screenshots
            skip_urls: List of URLs to skip (for resuming interrupted sessions)
        
        Returns:
            MetaAdsAutomationResult with full details
        """
        
        logger.info("=" * 80)
        logger.info("META ADS FULL AUTOMATION SESSION STARTED")
        logger.info(f"Search Query: {search_query}")
        logger.info(f"Subscriber: {subscriber_data.email}")
        logger.info(f"Max Ads: {max_ads} | Country: {country}")
        logger.info("=" * 80)
        
        skip_urls = skip_urls or []
        result = MetaAdsAutomationResult(
            search_query=search_query,
            ads_found=0,
            urls_extracted=0,
            subscriptions_attempted=0,
            subscriptions_successful=0,
            subscriptions_failed=0,
            timestamp=datetime.now().isoformat(),
            results=[]
        )
        
        try:
            # Step 1: Search Meta Ads Library
            logger.info(f"\n[STEP 1] Searching Meta Ads Library for '{search_query}'...")
            urls = await self.meta_scraper.search_ads(
                query=search_query,
                country=country,
                max_ads=max_ads
            )
            
            result.urls_extracted = len(urls)
            logger.info(f"[SUCCESS] Extracted {len(urls)} landing page URLs")
            
            if not urls:
                logger.warning("No URLs found - automation cancelled")
                return result
            
            # Filter out skip_urls
            urls = [url for url in urls if url not in skip_urls]
            logger.info(f"Processing {len(urls)} URLs (skipped {len(skip_urls)} previous)")
            
            # Step 2: Process each URL and subscribe
            logger.info(f"\n[STEP 2] Processing {len(urls)} landing pages...")
            for i, url in enumerate(urls, 1):
                logger.info(f"\n--- Processing URL {i}/{len(urls)}: {url}")
                
                try:
                    subscription_result = await self._process_and_subscribe(
                        url=url,
                        subscriber_data=subscriber_data,
                        take_screenshot=take_screenshots
                    )
                    
                    result.subscriptions_attempted += 1
                    
                    if subscription_result['success']:
                        result.subscriptions_successful += 1
                        logger.info(f"[SUCCESS] {subscriber_data.email} subscribed to {url}")
                    else:
                        result.subscriptions_failed += 1
                        logger.warning(f"[FAILED] {subscription_result.get('error', 'Unknown error')}")
                    
                    result.results.append(subscription_result)
                    
                    # Rate limiting between requests
                    if i < len(urls):
                        await asyncio.sleep(2)
                
                except Exception as e:
                    logger.error(f"Error processing URL {url}: {str(e)}")
                    result.subscriptions_failed += 1
                    result.results.append({
                        'url': url,
                        'success': False,
                        'error': str(e),
                        'timestamp': datetime.now().isoformat()
                    })
            
            # Step 3: Generate report
            logger.info("\n" + "=" * 80)
            logger.info("AUTOMATION SESSION COMPLETE")
            logger.info("=" * 80)
            logger.info(f"URLs Extracted:        {result.urls_extracted}")
            logger.info(f"Subscriptions Attempted: {result.subscriptions_attempted}")
            logger.info(f"Subscriptions Successful: {result.subscriptions_successful}")
            logger.info(f"Subscriptions Failed:    {result.subscriptions_failed}")
            
            if result.subscriptions_attempted > 0:
                success_rate = (result.subscriptions_successful / result.subscriptions_attempted) * 100
                logger.info(f"Success Rate:          {success_rate:.1f}%")
            
            logger.info("=" * 80)
            
            return result
        
        except Exception as e:
            logger.error(f"Fatal error in automation: {str(e)}")
            raise
    
    async def _process_and_subscribe(
        self,
        url: str,
        subscriber_data: SubscriberData,
        take_screenshot: bool = False
    ) -> Dict:
        """
        Process a single landing page and attempt subscription.
        
        Returns:
            Dictionary with subscription attempt details
        """
        
        subscription_result = {
            'url': url,
            'success': False,
            'email': subscriber_data.email,
            'timestamp': datetime.now().isoformat(),
            'error': None,
            'form_fields_found': 0,
            'detection_method': None
        }
        
        try:
            # Navigate to URL
            logger.info(f"Navigating to: {url}")
            if not await self.browser.navigate_to(url):
                subscription_result['error'] = "Failed to navigate to URL"
                return subscription_result
            
            # Wait for page to load
            await asyncio.sleep(2)
            
            # Get page HTML
            html_content = await self.browser.get_page_html()
            logger.info(f"Page loaded ({len(html_content)} bytes)")
            
            # Detect form fields (try AI first)
            logger.info("Detecting form fields...")
            fields = await self.form_detector.detect_fields_with_ai(html_content)
            detection_method = "ai"
            
            # Fall back to heuristic if AI doesn't find fields
            if not fields:
                logger.info("No fields found with AI, trying heuristic detection...")
                fields = self.form_detector.detect_fields_heuristic(html_content)
                detection_method = "heuristic"
            
            subscription_result['form_fields_found'] = len(fields)
            subscription_result['detection_method'] = detection_method
            
            if not fields:
                subscription_result['error'] = "No form fields detected"
                logger.warning(f"No form fields found on {url}")
                return subscription_result
            
            logger.info(f"Detected {len(fields)} form fields using {detection_method}")
            
            # Fill and submit form
            logger.info("Filling form fields...")
            if await self.form_filler.fill_and_submit(
                fields,
                subscriber_data,
                take_screenshot_before=take_screenshot,
                take_screenshot_after=take_screenshot
            ):
                subscription_result['success'] = True
                logger.info(f"[SUCCESS] Form submitted successfully")
            else:
                subscription_result['error'] = "Failed to fill or submit form"
                logger.warning("Form submission failed")
            
            return subscription_result
        
        except Exception as e:
            subscription_result['error'] = str(e)
            logger.error(f"Error processing URL: {str(e)}")
            return subscription_result
    
    async def run_with_callback(
        self,
        search_query: str,
        subscriber_data: SubscriberData,
        progress_callback: Optional[callable] = None,
        **kwargs
    ) -> MetaAdsAutomationResult:
        """
        Run automation with progress callbacks for UI integration.
        
        Args:
            search_query: Search term
            subscriber_data: Subscriber information
            progress_callback: Function to call with progress updates
            **kwargs: Additional arguments for run_full_automation
        
        Returns:
            MetaAdsAutomationResult
        """
        
        try:
            if progress_callback:
                progress_callback("Starting Meta Ads search...", 0)
            
            result = await self.run_full_automation(search_query, subscriber_data, **kwargs)
            
            if progress_callback:
                progress_callback(
                    f"Completed: {result.subscriptions_successful}/{result.subscriptions_attempted} successful",
                    100
                )
            
            return result
        
        except Exception as e:
            if progress_callback:
                progress_callback(f"Error: {str(e)}", 100)
            raise
    
    def export_results(self, output_file: str) -> str:
        """
        Export automation results to JSON file.
        
        Returns:
            Path to exported file
        """
        
        try:
            results = {
                'session_start': self.session_start.isoformat(),
                'session_end': datetime.now().isoformat(),
                'total_results': len(self.results),
                'results': self.results
            }
            
            with open(output_file, 'w') as f:
                import json
                json.dump(results, f, indent=2)
            
            logger.info(f"Results exported to {output_file}")
            return output_file
        
        except Exception as e:
            logger.error(f"Error exporting results: {str(e)}")
            raise
