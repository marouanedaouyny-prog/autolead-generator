import schedule
import time
import subprocess
import os
import json
import shutil
from datetime import datetime
from pathlib import Path


class LeadUpdateScheduler:
    """
    Scheduler for automated lead generation updates.
    
    This class:
    - Runs the scraper on a schedule
    - Cleans the scraped data
    - Archives old data versions
    - Manages the data directory
    """
    
    def __init__(self, data_dir='data', scraper_name='google_maps'):
        """
        Initialize the scheduler.
        
        Args:
            data_dir: Directory to store data files
            scraper_name: Name of the scrapy spider to run
        """
        self.data_dir = Path(data_dir)
        self.scraper_name = scraper_name
        
        # Create data directory if it doesn't exist
        self.data_dir.mkdir(exist_ok=True)
        
        # Archive directory
        self.archive_dir = self.data_dir / 'archive'
        self.archive_dir.mkdir(exist_ok=True)
        
        # Set up logging
        self.setup_logging()
    
    def setup_logging(self):
        """Set up logging configuration."""
        import logging
        
        log_file = self.data_dir / 'scheduler.log'
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s [%(name)s] %(levelname)s: %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('LeadUpdateScheduler')
    
    def run_scraper(self, query='italian restaurants', location='Paris', max_items=50):
        """
        Execute the scraper and generate new leads.
        
        Args:
            query: Search query for the spider
            location: Location for the search
            max_items: Maximum number of items to scrape
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = self.data_dir / f"raw_{timestamp}.json"
        
        self.logger.info(f"[{datetime.now()}] Starting scraper...")
        self.logger.info(f"Query: {query}, Location: {location}, Max items: {max_items}")
        
        try:
            # Run the scraper
            result = subprocess.run(
                [
                    'scrapy', 'crawl', self.scraper_name,
                    '-a', f'query={query}',
                    '-a', f'location={location}',
                    '-a', f'max_items={max_items}',
                    '-o', str(output_file)
                ],
                capture_output=True,
                text=True,
                cwd='lead_scraper'
            )
            
            if result.returncode == 0:
                self.logger.info(f"Scraping completed successfully")
                self.logger.debug(f"Output: {result.stdout}")
                
                # Run the cleaner
                self.run_cleaner(str(output_file), query, location)
                
                return True
            else:
                self.logger.error(f"Scraping failed: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error running scraper: {e}")
            return False
    
    def run_cleaner(self, input_file, query, location):
        """
        Run the data cleaner on scraped data.
        
        Args:
            input_file: Path to input JSON file
            query: Search query (used for naming)
            location: Location (used for naming)
        """
        self.logger.info(f"[{datetime.now()}] Running data cleaner...")
        
        # Parse query for filename
        query_slug = query.replace(' ', '_').replace('+', '_')
        location_slug = location.replace(' ', '_')
        
        # Determine min_rating based on query
        min_rating = None
        if 'top' in query.lower() or 'best' in query.lower():
            min_rating = 4.5
        
        output_file = self.data_dir / f"{query_slug}_{location_slug}_clean.csv"
        
        try:
            # Import and run cleaner
            from cleaner import clean_data
            
            clean_data(input_file, str(output_file), min_rating)
            self.logger.info(f"Data cleaning completed: {output_file}")
            
            # Update the latest symlink/file
            latest_file = self.data_dir / f"latest_{query_slug}_{location_slug}.csv"
            if latest_file.exists():
                latest_file.unlink()
            shutil.copy2(output_file, latest_file)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error running cleaner: {e}")
            return False
    
    def archive_old_data(self):
        """Archive old data files for reference."""
        self.logger.info(f"[{datetime.now()}] Archiving old data...")
        
        timestamp = datetime.now().strftime('%Y%m%d')
        
        # Find old raw files (older than 7 days)
        cutoff_date = datetime.now().timestamp() - (7 * 24 * 60 * 60)
        
        for file in self.data_dir.glob('raw_*.json'):
            if file.stat().st_mtime < cutoff_date:
                # Move to archive
                archive_name = self.archive_dir / f"{timestamp}_{file.name}"
                shutil.move(str(file), str(archive_name))
                self.logger.info(f"Archived: {file.name}")
        
        self.logger.info("Archiving completed")
    
    def list_available_files(self):
        """List all available lead files."""
        files = []
        
        for file in self.data_dir.glob('*_clean.csv'):
            files.append({
                'name': file.name,
                'size': file.stat().st_size,
                'modified': datetime.fromtimestamp(file.stat().st_mtime).isoformat()
            })
        
        return files
    
    def get_latest_file(self, query=None, location=None):
        """Get the latest cleaned file."""
        pattern = f"latest_*.csv" if not (query and location) else f"latest_{query}_{location}.csv"
        
        files = list(self.data_dir.glob(pattern))
        
        if files:
            latest = max(files, key=lambda f: f.stat().st_mtime)
            return str(latest)
        
        return None
    
    def start(self, schedule_time='03:00'):
        """
        Start the scheduling loop.
        
        Args:
            schedule_time: Time to run the scraper daily (HH:MM format)
        """
        self.logger.info(f"Starting scheduler, will run daily at {schedule_time}")
        
        # Schedule daily scraping
        schedule.every().day.at(schedule_time).do(
            self.run_scraper
        )
        
        # Also schedule archiving every week
        schedule.every().monday.at("03:30").do(self.archive_old_data)
        
        # Run once on startup
        self.logger.info("Running initial scrape on startup...")
        self.run_scraper()
        
        # Main loop
        while True:
            schedule.run_pending()
            time.sleep(60)
    
    def run_once(self, query='italian restaurants', location='Paris', max_items=50):
        """
        Run the scraper and cleaner once (for manual execution).
        
        Args:
            query: Search query
            location: Location
            max_items: Maximum items to scrape
        """
        return self.run_scraper(query, location, max_items)


def main():
    """Main entry point for the scheduler."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Lead Update Scheduler')
    parser.add_argument('--query', default='italian restaurants', help='Search query')
    parser.add_argument('--location', default='Paris', help='Location')
    parser.add_argument('--max-items', type=int, default=50, help='Maximum items to scrape')
    parser.add_argument('--schedule', default='03:00', help='Schedule time (HH:MM)')
    parser.add_argument('--daemon', action='store_true', help='Run as daemon')
    
    args = parser.parse_args()
    
    scheduler = LeadUpdateScheduler()
    
    if args.daemon:
        scheduler.start(args.schedule)
    else:
        scheduler.run_once(args.query, args.location, args.max_items)


if __name__ == '__main__':
    main()
