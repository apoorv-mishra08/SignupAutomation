"""
Utility functions for the newsletter scraper.
"""
import json
import asyncio
import logging
import time
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass, asdict

logger = logging.getLogger("newsletter_scraper")


@dataclass
class SubscriptionResult:
    """Result of a subscription attempt"""
    url: str
    email: str
    success: bool
    error_message: Optional[str] = None
    timestamp: Optional[str] = None
    detection_method: Optional[str] = None
    form_fields_found: int = 0


class RateLimiter:
    """Rate limiting to be respectful to websites"""
    
    def __init__(self, min_delay_seconds: float = 2.0):
        self.min_delay_seconds = min_delay_seconds
        self.last_request_time = 0
    
    async def wait(self):
        """Wait if necessary to maintain rate limit"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_delay_seconds:
            await asyncio.sleep(self.min_delay_seconds - elapsed)
        self.last_request_time = time.time()


class ResultLogger:
    """Logs subscription results to CSV and JSON"""
    
    def __init__(self, output_dir: Path = Path("data")):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.results: List[SubscriptionResult] = []
    
    def add_result(self, result: SubscriptionResult):
        """Add a result to the log"""
        self.results.append(result)
        self._write_to_file(result)
    
    def _write_to_file(self, result: SubscriptionResult):
        """Write result to JSON log file"""
        json_file = self.output_dir / "subscriptions.jsonl"
        
        with open(json_file, "a") as f:
            f.write(json.dumps(asdict(result)) + "\n")
        
        logger.info(f"Result logged: {result.email} - {'✓' if result.success else '✗'}")
    
    def get_summary(self) -> dict:
        """Get summary statistics"""
        total = len(self.results)
        successful = sum(1 for r in self.results if r.success)
        
        return {
            "total_attempts": total,
            "successful": successful,
            "failed": total - successful,
            "success_rate": (successful / total * 100) if total > 0 else 0
        }


def load_subscriber_list(filepath: Path) -> List[dict]:
    """
    Load subscriber list from JSON file.
    Expected format:
    [
        {"name": "John Doe", "email": "john@example.com", "company": "Acme Corp"},
        ...
    ]
    """
    try:
        with open(filepath, "r") as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            raise ValueError("Subscriber list must be a JSON array")
        
        logger.info(f"Loaded {len(data)} subscribers from {filepath}")
        return data
    
    except Exception as e:
        logger.error(f"Failed to load subscriber list: {str(e)}")
        raise


def load_url_list(filepath: Path) -> List[str]:
    """
    Load URL list from file (JSON array or newline-separated).
    """
    try:
        with open(filepath, "r") as f:
            content = f.read()
        
        # Try JSON first
        try:
            urls = json.loads(content)
            if isinstance(urls, list):
                return [str(url).strip() for url in urls]
        except json.JSONDecodeError:
            pass
        
        # Fall back to newline-separated
        urls = [line.strip() for line in content.split("\n") if line.strip()]
        
        logger.info(f"Loaded {len(urls)} URLs from {filepath}")
        return urls
    
    except Exception as e:
        logger.error(f"Failed to load URL list: {str(e)}")
        raise


def validate_email(email: str) -> bool:
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def create_example_files(base_path: Path = Path("data")):
    """Create example input files"""
    
    base_path.mkdir(exist_ok=True)
    
    # Example subscribers
    subscribers = [
        {
            "name": "John Smith",
            "email": "john.smith@techcorp.com",
            "company": "Tech Corp"
        },
        {
            "name": "Sarah Johnson",
            "email": "sarah.j@marketing.io",
            "company": "Marketing IO"
        }
    ]
    
    with open(base_path / "subscribers.json", "w") as f:
        json.dump(subscribers, f, indent=2)
    
    # Example URLs
    urls = [
        "https://example-newsletter.com/subscribe",
        "https://another-site.com/email-signup",
    ]
    
    with open(base_path / "urls.json", "w") as f:
        json.dump(urls, f, indent=2)
    
    logger.info("Example files created in 'data/' directory")
