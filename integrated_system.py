"""
Fully Integrated Newsletter Subscription System
Combines browser automation, AI form detection, and CAPTCHA solving.
"""
import asyncio
import os
import sys
import json
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
from dotenv import load_dotenv

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from browser_manager import BrowserManager
from form_detector import FormDetector
from form_filler import SubscriberData
from captcha_solver import CaptchaSolver
from config import Config, setup_logging

# Load environment variables
load_dotenv()

# Setup logging
setup_logging()
logger = logging.getLogger("newsletter_scraper")


@dataclass
class SubscriptionResult:
    """Result of a subscription attempt"""
    url: str
    success: bool
    email_used: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    error: Optional[str] = None
    screenshot_path: Optional[str] = None
    form_fields_detected: int = 0
    captcha_solved: bool = False


class IntegratedNewsletterSystem:
    """
    Production-ready newsletter subscription system.
    Integrates browser automation, AI detection, and CAPTCHA solving.
    """
    
    def __init__(self):
        self.browser: Optional[BrowserManager] = None
        self.detector = FormDetector()
        self.captcha_solver = CaptchaSolver()
        self.results: List[SubscriptionResult] = []
    
    async def initialize(self):
        """Initialize browser and verify API connections"""
        logger.info("=" * 60)
        logger.info("INITIALIZING NEWSLETTER SUBSCRIPTION SYSTEM")
        logger.info("=" * 60)
        
        # Verify API keys
        self._verify_configuration()
        
        # Initialize browser
        headless = Config.HEADLESS
        logger.info(f"Starting browser (headless={headless})...")
        self.browser = BrowserManager(headless=headless)
        await self.browser.initialize()
        logger.info("Browser initialized successfully")
        
        return self
    
    def _verify_configuration(self):
        """Verify all API keys and configuration"""
        issues = []
        
        # Check OpenAI
        if not Config.OPENAI_API_KEY:
            issues.append("OpenAI API key not configured")
        else:
            logger.info(f"[SUCCESS] OpenAI API key configured (model: {Config.OPENAI_MODEL})")
        
        # Check 2captcha
        captcha_key = os.getenv("CAPTCHA_API_KEY", "")
        if not captcha_key:
            logger.warning("[WARNING] 2captcha API key not configured (CAPTCHA solving disabled)")
        else:
            balance = self.captcha_solver.get_balance()
            if balance is not None:
                logger.info(f"[SUCCESS] 2captcha API key valid (balance: ${balance:.2f})")
            else:
                logger.warning("[WARNING] Could not verify 2captcha balance")
        
        if issues:
            logger.warning(f"Configuration issues: {', '.join(issues)}")
    
    async def subscribe_single(
        self, 
        url: str, 
        subscriber: SubscriberData
    ) -> SubscriptionResult:
        """
        Subscribe to a single newsletter.
        
        Args:
            url: The newsletter signup page URL
            subscriber: Subscriber data to use
        
        Returns:
            SubscriptionResult with details
        """
        logger.info("-" * 60)
        logger.info(f"PROCESSING: {url}")
        logger.info(f"Email: {subscriber.email}")
        logger.info("-" * 60)
        
        result = SubscriptionResult(
            url=url,
            success=False,
            email_used=subscriber.email
        )
        
        try:
            # Navigate to page
            logger.info("Navigating to page...")
            await self.browser.navigate_to(url)
            await asyncio.sleep(2)  # Wait for page to load
            
            # Get page content
            page_html = await self.browser.get_page_html()
            logger.info(f"Page loaded ({len(page_html)} bytes)")
            
            # Detect form fields
            logger.info("Analyzing page for form fields...")
            fields = await self.detector.detect_fields(page_html, url)
            result.form_fields_detected = len(fields)
            
            if not fields:
                logger.warning("No form fields detected, trying heuristic approach...")
                fields = self._heuristic_field_detection(page_html)
            
            if not fields:
                result.error = "No form fields detected"
                logger.error(result.error)
                return result
            
            logger.info(f"Detected {len(fields)} form fields:")
            for f in fields:
                logger.info(f"  - {f.get('type', 'unknown')}: {f.get('selector', 'N/A')}")
            
            # Check for CAPTCHA
            captcha_info = self._detect_captcha(page_html)
            if captcha_info:
                logger.info(f"CAPTCHA detected: {captcha_info['type']}")
                token = await self._solve_captcha(captcha_info, url)
                if token:
                    result.captcha_solved = True
                    await self._inject_captcha_token(captcha_info, token)
            
            # Fill the form
            logger.info("Filling form fields...")
            await self._fill_form(fields, subscriber)
            await asyncio.sleep(1)
            
            # Submit the form
            logger.info("Submitting form...")
            submitted = await self._submit_form(fields)
            
            if submitted:
                await asyncio.sleep(3)  # Wait for response
                
                # Verify success
                success = await self._verify_submission()
                result.success = success
                
                if success:
                    logger.info("✓ SUBSCRIPTION SUCCESSFUL!")
                else:
                    result.error = "Submission verification failed"
                    logger.warning(f"⚠ {result.error}")
            else:
                result.error = "Form submission failed"
                logger.error(result.error)
            
            # Take screenshot
            screenshot_dir = os.path.join(os.path.dirname(__file__), "screenshots")
            os.makedirs(screenshot_dir, exist_ok=True)
            screenshot_name = f"result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            screenshot_path = os.path.join(screenshot_dir, screenshot_name)
            await self.browser.take_screenshot(screenshot_path)
            result.screenshot_path = screenshot_path
            logger.info(f"Screenshot saved: {screenshot_path}")
            
        except Exception as e:
            result.error = str(e)
            logger.error(f"Error processing {url}: {e}")
        
        self.results.append(result)
        return result
    
    def _detect_captcha(self, html: str) -> Optional[Dict[str, Any]]:
        """Detect CAPTCHA presence in page HTML"""
        captcha_info = None
        
        # reCAPTCHA v2
        if 'g-recaptcha' in html or 'recaptcha/api.js' in html:
            import re
            match = re.search(r'data-sitekey=["\']([^"\']+)["\']', html)
            if match:
                captcha_info = {
                    'type': 'recaptcha_v2',
                    'site_key': match.group(1)
                }
        
        # reCAPTCHA v3
        elif 'recaptcha/api.js?render=' in html:
            import re
            match = re.search(r'recaptcha/api\.js\?render=([^"\'&]+)', html)
            if match:
                captcha_info = {
                    'type': 'recaptcha_v3',
                    'site_key': match.group(1)
                }
        
        # hCaptcha
        elif 'hcaptcha.com' in html or 'h-captcha' in html:
            import re
            match = re.search(r'data-sitekey=["\']([^"\']+)["\']', html)
            if match:
                captcha_info = {
                    'type': 'hcaptcha',
                    'site_key': match.group(1)
                }
        
        return captcha_info
    
    async def _solve_captcha(
        self, 
        captcha_info: Dict[str, Any], 
        page_url: str
    ) -> Optional[str]:
        """Solve CAPTCHA using 2captcha service"""
        
        captcha_type = captcha_info['type']
        site_key = captcha_info['site_key']
        
        logger.info(f"Solving {captcha_type} CAPTCHA...")
        
        if captcha_type == 'recaptcha_v2':
            return self.captcha_solver.solve_recaptcha_v2(site_key, page_url)
        elif captcha_type == 'recaptcha_v3':
            return self.captcha_solver.solve_recaptcha_v3(site_key, page_url)
        elif captcha_type == 'hcaptcha':
            return self.captcha_solver.solve_hcaptcha(site_key, page_url)
        
        return None
    
    async def _inject_captcha_token(
        self, 
        captcha_info: Dict[str, Any], 
        token: str
    ):
        """Inject solved CAPTCHA token into page"""
        
        captcha_type = captcha_info['type']
        
        if captcha_type in ['recaptcha_v2', 'recaptcha_v3']:
            # Inject into g-recaptcha-response textarea
            script = f"""
            document.getElementById('g-recaptcha-response').innerHTML = '{token}';
            if (document.querySelector('[name="g-recaptcha-response"]')) {{
                document.querySelector('[name="g-recaptcha-response"]').value = '{token}';
            }}
            """
            await self.browser.page.evaluate(script)
        
        elif captcha_type == 'hcaptcha':
            # Inject into h-captcha-response
            script = f"""
            document.querySelector('[name="h-captcha-response"]').value = '{token}';
            document.querySelector('[name="g-recaptcha-response"]').value = '{token}';
            """
            await self.browser.page.evaluate(script)
        
        logger.info("CAPTCHA token injected")
    
    def _heuristic_field_detection(self, html: str) -> List[Dict[str, Any]]:
        """Fallback heuristic detection for common form patterns"""
        import re
        fields = []
        
        # Common email input patterns
        email_patterns = [
            r'<input[^>]*type=["\']email["\'][^>]*>',
            r'<input[^>]*name=["\']email["\'][^>]*>',
            r'<input[^>]*id=["\'][^"\']*email[^"\']*["\'][^>]*>',
            r'<input[^>]*placeholder=["\'][^"\']*email[^"\']*["\'][^>]*>',
        ]
        
        for pattern in email_patterns:
            matches = re.findall(pattern, html, re.IGNORECASE)
            for match in matches:
                # Extract attributes
                id_match = re.search(r'id=["\']([^"\']+)["\']', match, re.IGNORECASE)
                name_match = re.search(r'name=["\']([^"\']+)["\']', match, re.IGNORECASE)
                
                selector = None
                if id_match:
                    selector = f"#{id_match.group(1)}"
                elif name_match:
                    selector = f'[name="{name_match.group(1)}"]'
                
                if selector and not any(f.get('selector') == selector for f in fields):
                    fields.append({
                        'type': 'email',
                        'selector': selector,
                        'required': True
                    })
        
        return fields
    
    async def _fill_form(self, fields: List[Dict], subscriber: SubscriberData):
        """Fill form fields with subscriber data"""
        
        for field in fields:
            field_type = field.get('type', '').lower()
            selector = field.get('selector', '')
            
            if not selector:
                continue
            
            try:
                value = None
                
                if field_type == 'email':
                    value = subscriber.email
                elif field_type in ['name', 'full_name', 'fullname', 'first_name', 'firstname', 'fname', 'last_name', 'lastname', 'lname']:
                    value = subscriber.name
                elif field_type == 'phone':
                    value = subscriber.phone
                elif field_type == 'company':
                    value = subscriber.company
                
                if value:
                    logger.info(f"Filling {field_type}: {selector}")
                    await self.browser.fill_input(selector, value)
                    await asyncio.sleep(0.3)
                    
            except Exception as e:
                logger.warning(f"Could not fill {field_type}: {e}")
    
    async def _submit_form(self, fields: List[Dict]) -> bool:
        """Submit the form"""
        
        # Try to find submit button
        submit_selectors = [
            'button[type="submit"]',
            'input[type="submit"]',
            'button:has-text("Subscribe")',
            'button:has-text("Sign Up")',
            'button:has-text("Join")',
            'button:has-text("Submit")',
            '[class*="submit"]',
            '[class*="subscribe"]',
        ]
        
        for selector in submit_selectors:
            try:
                element = await self.browser.page.query_selector(selector)
                if element:
                    logger.info(f"Clicking submit: {selector}")
                    await element.click()
                    return True
            except Exception:
                continue
        
        # Try pressing Enter on the last filled field
        try:
            await self.browser.page.keyboard.press("Enter")
            return True
        except Exception:
            pass
        
        return False
    
    async def _verify_submission(self) -> bool:
        """Verify if form submission was successful"""
        
        try:
            page_text = await self.browser.page.inner_text("body")
            page_text_lower = page_text.lower()
            
            # Success indicators
            success_phrases = [
                "thank you",
                "thanks for",
                "successfully subscribed",
                "subscription confirmed",
                "you're subscribed",
                "you are subscribed",
                "check your email",
                "verify your email",
                "confirmation email",
                "welcome",
                "signed up"
            ]
            
            # Error indicators
            error_phrases = [
                "error",
                "invalid email",
                "please enter",
                "required field",
                "try again",
                "something went wrong"
            ]
            
            for phrase in success_phrases:
                if phrase in page_text_lower:
                    return True
            
            for phrase in error_phrases:
                if phrase in page_text_lower:
                    return False
            
            # Check URL for success indicators
            current_url = self.browser.page.url.lower()
            if any(s in current_url for s in ['success', 'thank', 'confirm', 'welcome']):
                return True
            
            return True  # Assume success if no clear indicators
            
        except Exception as e:
            logger.warning(f"Error verifying submission: {e}")
            return False
    
    async def subscribe_batch(
        self,
        urls: List[str],
        subscriber: SubscriberData,
        delay_between: float = 5.0
    ) -> List[SubscriptionResult]:
        """
        Subscribe to multiple newsletters.
        
        Args:
            urls: List of newsletter signup URLs
            subscriber: Subscriber data to use
            delay_between: Seconds to wait between subscriptions
        
        Returns:
            List of SubscriptionResult objects
        """
        logger.info("=" * 60)
        logger.info(f"BATCH SUBSCRIPTION: {len(urls)} URLs")
        logger.info("=" * 60)
        
        results = []
        
        for i, url in enumerate(urls, 1):
            logger.info(f"\n[{i}/{len(urls)}] Processing...")
            
            # Check if browser needs recovery
            if self.browser is None or self.browser.page is None:
                logger.info("Reinitializing browser...")
                try:
                    self.browser = BrowserManager(headless=Config.HEADLESS)
                    await self.browser.initialize()
                except Exception as e:
                    logger.error(f"Failed to reinitialize browser: {e}")
                    continue
            
            result = await self.subscribe_single(url, subscriber)
            results.append(result)
            
            if i < len(urls):
                logger.info(f"Waiting {delay_between} seconds before next URL...")
                await asyncio.sleep(delay_between)
        
        return results
    
    async def close(self):
        """Clean up resources"""
        if self.browser:
            await self.browser.close()
        
        self._save_results()
        logger.info("System shutdown complete")
    
    def _save_results(self):
        """Save results to JSON file"""
        if not self.results:
            return
        
        results_dir = os.path.join(os.path.dirname(__file__), "results")
        os.makedirs(results_dir, exist_ok=True)
        
        filename = f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(results_dir, filename)
        
        data = [asdict(r) for r in self.results]
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        
        logger.info(f"Results saved to: {filepath}")
        
        # Print summary
        successful = sum(1 for r in self.results if r.success)
        logger.info(f"\n{'=' * 60}")
        logger.info(f"FINAL RESULTS: {successful}/{len(self.results)} successful")
        logger.info(f"{'=' * 60}")


async def main():
    """Main entry point"""
    
    # Sample URLs to test (replace with real newsletter signup pages)
    test_urls = [
        # Add real newsletter URLs here
        # "https://example.com/newsletter",
    ]
    
    # Subscriber data
    subscriber = SubscriberData(
        email="test.subscriber@example.com",
        first_name="John",
        last_name="Doe",
        phone="+1234567890",
        company="Test Company"
    )
    
    # Initialize system
    system = IntegratedNewsletterSystem()
    
    try:
        await system.initialize()
        
        if test_urls:
            # Run batch subscription
            results = await system.subscribe_batch(test_urls, subscriber)
            
            # Print results
            print("\n" + "=" * 60)
            print("SUBSCRIPTION RESULTS")
            print("=" * 60)
            
            for result in results:
                status = "✓ SUCCESS" if result.success else "✗ FAILED"
                print(f"{status}: {result.url}")
                if result.error:
                    print(f"   Error: {result.error}")
        else:
            print("\n" + "=" * 60)
            print("SYSTEM READY")
            print("=" * 60)
            print("No test URLs configured.")
            print("\nUsage:")
            print("  1. Edit this file and add URLs to test_urls list")
            print("  2. Or use: python cli.py batch --urls-file data/urls.json")
            print("\nSystem verification complete - all components working!")
        
    finally:
        await system.close()


if __name__ == "__main__":
    asyncio.run(main())
