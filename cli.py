"""
Command-line interface for the newsletter scraper.
Provides easy access to common operations.
"""
import asyncio
import argparse
import sys
from pathlib import Path
from typing import Optional

from config import Config, logger
from main import NewsletterScraper
from utils import load_url_list, load_subscriber_list, create_example_files, validate_email


class NewsletterScraperCLI:
    """Command-line interface for newsletter scraper"""
    
    def __init__(self):
        self.scraper: Optional[NewsletterScraper] = None
    
    async def init_scraper(self):
        """Initialize the scraper"""
        Config.validate()
        self.scraper = NewsletterScraper(Config)
        await self.scraper.browser.initialize()
    
    async def cleanup_scraper(self):
        """Clean up scraper resources"""
        if self.scraper:
            await self.scraper.cleanup()
    
    async def run_batch(
        self,
        urls_file: str,
        subscribers_file: str,
        use_ai: bool = True,
        screenshots: bool = False
    ):
        """Run batch subscription processing"""
        
        try:
            # Load data
            urls = load_url_list(Path(urls_file))
            subscribers = load_subscriber_list(Path(subscribers_file))
            
            logger.info(f"Starting batch: {len(urls)} URLs × {len(subscribers)} subscribers")
            
            # Process
            results = await self.scraper.process_batch(
                urls,
                subscribers,
                use_ai_detection=use_ai,
                take_screenshots=screenshots
            )
            
            # Print summary
            self._print_results_summary(results)
            
        except Exception as e:
            logger.error(f"Batch processing failed: {str(e)}")
            return False
        
        return True
    
    async def run_single_url(
        self,
        url: str,
        name: str,
        email: str,
        company: Optional[str] = None,
        use_ai: bool = True
    ):
        """Process a single URL"""
        
        if not validate_email(email):
            logger.error(f"Invalid email: {email}")
            return False
        
        try:
            from form_filler import SubscriberData
            
            subscriber_data = SubscriberData(
                name=name,
                email=email,
                company=company
            )
            
            result = await self.scraper.process_url(
                url,
                subscriber_data,
                use_ai_detection=use_ai
            )
            
            print("\n" + "=" * 50)
            print("RESULT")
            print("=" * 50)
            print(f"URL: {result.url}")
            print(f"Email: {result.email}")
            print(f"Status: {'✓ SUCCESS' if result.success else '✗ FAILED'}")
            if result.error_message:
                print(f"Error: {result.error_message}")
            print(f"Detection Method: {result.detection_method}")
            print(f"Fields Found: {result.form_fields_found}")
            print("=" * 50)
            
            return result.success
        
        except Exception as e:
            logger.error(f"Failed to process URL: {str(e)}")
            return False
    
    def _print_results_summary(self, results):
        """Print summary of results"""
        
        print("\n" + "=" * 70)
        print("SUBSCRIPTION PROCESSING SUMMARY".center(70))
        print("=" * 70)
        
        success_count = sum(1 for r in results if r.success)
        total = len(results)
        
        for result in results:
            status = "✓" if result.success else "✗"
            print(f"{status} {result.email:30} {result.url}")
            if result.error_message:
                print(f"  └─ Error: {result.error_message}")
        
        print("=" * 70)
        print(f"Total Attempts: {total}")
        print(f"Successful: {success_count}")
        print(f"Failed: {total - success_count}")
        print(f"Success Rate: {success_count / total * 100:.1f}%")
        print("=" * 70 + "\n")


async def main():
    """Main CLI entry point"""
    
    parser = argparse.ArgumentParser(
        description="Newsletter Subscription Automation Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process batch from files
  python cli.py batch -u data/urls.json -s data/subscribers.json
  
  # Process single URL with AI detection
  python cli.py single \\
    -url https://example.com/subscribe \\
    -n "John Doe" \\
    -e john@example.com \\
    -c "Acme Corp" \\
    --ai
  
  # Create example files
  python cli.py init
  
  # List configuration
  python cli.py config
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Batch command
    batch_parser = subparsers.add_parser("batch", help="Process batch of URLs")
    batch_parser.add_argument(
        "-u", "--urls",
        default="data/urls.json",
        help="Path to URLs file (JSON or newline-separated)"
    )
    batch_parser.add_argument(
        "-s", "--subscribers",
        default="data/subscribers.json",
        help="Path to subscribers file (JSON)"
    )
    batch_parser.add_argument(
        "--ai",
        action="store_true",
        help="Use AI-based form detection (requires OPENAI_API_KEY)"
    )
    batch_parser.add_argument(
        "--screenshots",
        action="store_true",
        help="Save screenshots before and after form filling"
    )
    
    # Single URL command
    single_parser = subparsers.add_parser("single", help="Process single URL")
    single_parser.add_argument(
        "-url", "--url",
        required=True,
        help="URL to process"
    )
    single_parser.add_argument(
        "-n", "--name",
        required=True,
        help="Subscriber name"
    )
    single_parser.add_argument(
        "-e", "--email",
        required=True,
        help="Subscriber email"
    )
    single_parser.add_argument(
        "-c", "--company",
        help="Subscriber company"
    )
    single_parser.add_argument(
        "--ai",
        action="store_true",
        help="Use AI-based form detection"
    )
    
    # Init command
    subparsers.add_parser("init", help="Create example files")
    
    # Config command
    subparsers.add_parser("config", help="Show configuration")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Initialize CLI
    cli = NewsletterScraperCLI()
    
    try:
        if args.command == "init":
            create_example_files()
            print("✓ Example files created in 'data/' directory")
            return 0
        
        elif args.command == "config":
            print("\nCurrent Configuration:")
            print("-" * 50)
            for key, value in Config.to_dict().items():
                print(f"{key:30} {value}")
            print("-" * 50)
            print(f"Log Level: {Config.LOG_LEVEL}")
            print(f"OpenAI API Key: {'✓ Set' if Config.OPENAI_API_KEY else '✗ Not Set'}")
            print()
            return 0
        
        elif args.command == "batch":
            await cli.init_scraper()
            success = await cli.run_batch(
                args.urls,
                args.subscribers,
                use_ai=args.ai,
                screenshots=args.screenshots
            )
            return 0 if success else 1
        
        elif args.command == "single":
            await cli.init_scraper()
            success = await cli.run_single_url(
                args.url,
                args.name,
                args.email,
                args.company,
                use_ai=args.ai
            )
            return 0 if success else 1
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        return 130
    
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        return 1
    
    finally:
        await cli.cleanup_scraper()


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
