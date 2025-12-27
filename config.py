"""
Configuration management for the newsletter scraper application.
Loads settings from environment variables and config files.
"""
import os
import sys
import json
import logging
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Central configuration class"""
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4-vision-preview")
    
    # CAPTCHA Configuration
    CAPTCHA_API_KEY: str = os.getenv("CAPTCHA_API_KEY", "")
    
    # Browser Configuration
    HEADLESS: bool = os.getenv("HEADLESS", "false").lower() == "true"
    TIMEOUT: int = int(os.getenv("TIMEOUT", "30000"))
    WAIT_FOR_LOAD: int = int(os.getenv("WAIT_FOR_LOAD", "5000"))
    
    # Rate Limiting
    MIN_DELAY_BETWEEN_REQUESTS: int = int(os.getenv("MIN_DELAY_BETWEEN_REQUESTS", "2"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Determine log directory based on execution mode (frozen or script)
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        _BASE_DIR = Path(sys.executable).parent
    else:
        # Running as script
        _BASE_DIR = Path(__file__).parent
        
    LOG_DIR: Path = _BASE_DIR / "logs"
    
    @classmethod
    def validate(cls) -> bool:
        """Validate critical configuration"""
        if not cls.OPENAI_API_KEY:
            logging.warning("OPENAI_API_KEY not set. AI-based field detection will be limited.")
        return True
    
    @classmethod
    def to_dict(cls) -> dict:
        """Convert config to dictionary"""
        return {
            "openai_model": cls.OPENAI_MODEL,
            "headless": cls.HEADLESS,
            "timeout": cls.TIMEOUT,
            "wait_for_load": cls.WAIT_FOR_LOAD,
            "min_delay": cls.MIN_DELAY_BETWEEN_REQUESTS,
            "max_retries": cls.MAX_RETRIES,
        }


def setup_logging(level: str = "INFO") -> logging.Logger:
    """Configure logging with file and console handlers"""
    log_dir = Config.LOG_DIR
    log_dir.mkdir(exist_ok=True)
    
    logger = logging.getLogger("newsletter_scraper")
    logger.setLevel(getattr(logging, level))
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, level))
    
    # File handler
    file_handler = logging.FileHandler(
        log_dir / "scraper.log"
    )
    file_handler.setLevel(logging.DEBUG)
    
    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger

# Initialize logger
logger = setup_logging(Config.LOG_LEVEL)
