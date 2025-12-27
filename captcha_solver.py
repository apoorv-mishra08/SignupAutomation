"""
CAPTCHA Solver using 2captcha API.
Handles reCAPTCHA v2, v3, and hCaptcha.
"""
import os
import time
import logging
import requests
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("newsletter_scraper")


class CaptchaSolver:
    """Solves CAPTCHAs using 2captcha service"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("CAPTCHA_API_KEY", "")
        self.base_url = "http://2captcha.com"
        
        if not self.api_key:
            logger.warning("2captcha API key not configured. CAPTCHA solving disabled.")
    
    def solve_recaptcha_v2(self, site_key: str, page_url: str) -> Optional[str]:
        """
        Solve reCAPTCHA v2
        
        Args:
            site_key: The site key (data-sitekey attribute)
            page_url: The URL of the page with the CAPTCHA
        
        Returns:
            The solved CAPTCHA token or None if failed
        """
        if not self.api_key:
            logger.error("Cannot solve CAPTCHA: API key not configured")
            return None
        
        try:
            # Submit CAPTCHA for solving
            submit_url = f"{self.base_url}/in.php"
            params = {
                "key": self.api_key,
                "method": "userrecaptcha",
                "googlekey": site_key,
                "pageurl": page_url,
                "json": 1
            }
            
            logger.info(f"Submitting reCAPTCHA v2 for solving...")
            response = requests.get(submit_url, params=params, timeout=30)
            result = response.json()
            
            if result.get("status") != 1:
                logger.error(f"CAPTCHA submit failed: {result.get('request')}")
                return None
            
            captcha_id = result.get("request")
            logger.info(f"CAPTCHA submitted. ID: {captcha_id}")
            
            # Poll for result
            return self._poll_for_result(captcha_id)
            
        except Exception as e:
            logger.error(f"Error solving reCAPTCHA: {str(e)}")
            return None
    
    def solve_recaptcha_v3(
        self, 
        site_key: str, 
        page_url: str, 
        action: str = "submit",
        min_score: float = 0.3
    ) -> Optional[str]:
        """
        Solve reCAPTCHA v3
        
        Args:
            site_key: The site key
            page_url: The URL of the page
            action: The action parameter
            min_score: Minimum score required
        
        Returns:
            The solved CAPTCHA token or None if failed
        """
        if not self.api_key:
            return None
        
        try:
            submit_url = f"{self.base_url}/in.php"
            params = {
                "key": self.api_key,
                "method": "userrecaptcha",
                "googlekey": site_key,
                "pageurl": page_url,
                "version": "v3",
                "action": action,
                "min_score": min_score,
                "json": 1
            }
            
            logger.info(f"Submitting reCAPTCHA v3 for solving...")
            response = requests.get(submit_url, params=params, timeout=30)
            result = response.json()
            
            if result.get("status") != 1:
                logger.error(f"CAPTCHA submit failed: {result.get('request')}")
                return None
            
            captcha_id = result.get("request")
            return self._poll_for_result(captcha_id)
            
        except Exception as e:
            logger.error(f"Error solving reCAPTCHA v3: {str(e)}")
            return None
    
    def solve_hcaptcha(self, site_key: str, page_url: str) -> Optional[str]:
        """
        Solve hCaptcha
        
        Args:
            site_key: The site key (data-sitekey attribute)
            page_url: The URL of the page
        
        Returns:
            The solved CAPTCHA token or None if failed
        """
        if not self.api_key:
            return None
        
        try:
            submit_url = f"{self.base_url}/in.php"
            params = {
                "key": self.api_key,
                "method": "hcaptcha",
                "sitekey": site_key,
                "pageurl": page_url,
                "json": 1
            }
            
            logger.info(f"Submitting hCaptcha for solving...")
            response = requests.get(submit_url, params=params, timeout=30)
            result = response.json()
            
            if result.get("status") != 1:
                logger.error(f"CAPTCHA submit failed: {result.get('request')}")
                return None
            
            captcha_id = result.get("request")
            return self._poll_for_result(captcha_id)
            
        except Exception as e:
            logger.error(f"Error solving hCaptcha: {str(e)}")
            return None
    
    def _poll_for_result(self, captcha_id: str, max_attempts: int = 60) -> Optional[str]:
        """Poll 2captcha API for the solved CAPTCHA result"""
        
        result_url = f"{self.base_url}/res.php"
        params = {
            "key": self.api_key,
            "action": "get",
            "id": captcha_id,
            "json": 1
        }
        
        for attempt in range(max_attempts):
            time.sleep(5)  # Wait 5 seconds between checks
            
            try:
                response = requests.get(result_url, params=params, timeout=30)
                result = response.json()
                
                if result.get("status") == 1:
                    token = result.get("request")
                    logger.info(f"CAPTCHA solved successfully!")
                    return token
                
                if result.get("request") == "CAPCHA_NOT_READY":
                    logger.debug(f"CAPTCHA not ready, attempt {attempt + 1}/{max_attempts}")
                    continue
                
                # Other error
                logger.error(f"CAPTCHA error: {result.get('request')}")
                return None
                
            except Exception as e:
                logger.error(f"Error polling CAPTCHA result: {str(e)}")
                continue
        
        logger.error("CAPTCHA solving timed out")
        return None
    
    def get_balance(self) -> Optional[float]:
        """Get current 2captcha balance"""
        if not self.api_key:
            return None
        
        try:
            url = f"{self.base_url}/res.php"
            params = {
                "key": self.api_key,
                "action": "getbalance",
                "json": 1
            }
            
            response = requests.get(url, params=params, timeout=10)
            result = response.json()
            
            if result.get("status") == 1:
                return float(result.get("request", 0))
            
            return None
        except Exception as e:
            logger.error(f"Error getting balance: {str(e)}")
            return None
