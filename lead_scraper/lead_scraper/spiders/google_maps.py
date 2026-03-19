import scrapy
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import re
from lead_scraper.items import LeadItem


class GoogleMapsSpider(scrapy.Spider):
    """
    Spider for scraping Google Maps for business listings.
    
    Usage:
        scrapy crawl google_maps -a query="italian restaurants" -a location="Paris" -o output.json
    """
    name = 'google_maps'
    allowed_domains = ['google.com', 'maps.google.com']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Set up Chrome options for headless mode
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Initialize the driver
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
        except Exception as e:
            self.logger.error(f"Failed to initialize Chrome driver: {e}")
            self.driver = None
        
        # Default parameters
        self.query = kwargs.get('query', 'restaurants')
        self.location = kwargs.get('location', 'Paris')
        self.max_items = int(kwargs.get('max_items', 50))
        
    def start_requests(self):
        """Generate starting URLs for scraping."""
        # Build the search URL
        search_query = f"{self.query}+{self.location}".replace(' ', '+')
        url = f"https://www.google.com/maps/search/{search_query}"
        
        self.logger.info(f"Starting scrape with query: {self.query} in {self.location}")
        
        yield scrapy.Request(url=url, callback=self.parse, dont_filter=True)
    
    def parse(self, response):
        """Parse the Google Maps search results page."""
        if not self.driver:
            self.logger.error("Driver not initialized")
            return
        
        self.driver.get(response.url)
        time.sleep(5)  # Wait for page to load
        
        # Scroll to load more results
        scroll_count = 0
        max_scrolls = 5
        
        while scroll_count < max_scrolls:
            try:
                # Scroll down
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                # Try to find and click "Load More" button if it exists
                try:
                    load_more_btn = self.driver.find_element(By.CSS_SELECTOR, 
                        "button[aria-label='Load more']")
                    load_more_btn.click()
                    time.sleep(2)
                except:
                    pass
                
                scroll_count += 1
            except Exception as e:
                self.logger.debug(f"Scroll error: {e}")
                break
        
        # Get page source for Scrapy to parse
        page_source = self.driver.page_source
        selector = Selector(text=page_source)
        
        # Find all business listings
        # Note: Google Maps uses dynamic classes, so we use various selectors
        listings = selector.css('div[role="article"]')
        
        if not listings:
            # Try alternative selector
            listings = selector.xpath('//div[contains(@class, "Nv2PK")]')
        
        self.logger.info(f"Found {len(listings)} listings")
        
        items_scraped = 0
        
        for listing in listings:
            if items_scraped >= self.max_items:
                break
                
            item = LeadItem()
            
            # Extract name
            try:
                name = listing.css('.fontHeadlineSmall::text').get()
                if not name:
                    name = listing.xpath('.//div[contains(@class, "fontHeadlineSmall")]/text()').get()
                item['name'] = name.strip() if name else ''
            except:
                item['name'] = ''
            
            # Extract rating
            try:
                rating = listing.css('.fontBodyMedium span[aria-hidden="true"]::text').get()
                if not rating:
                    rating = listing.xpath('.//span[contains(@class, "UY7F9")]/text()').get()
                item['rating'] = rating.strip() if rating else ''
            except:
                item['rating'] = ''
            
            # Extract address
            try:
                address = listing.css('.fontBodyMedium span[jsinstance]::text').get()
                if not address:
                    address = listing.xpath('.//div[contains(@class, "W4Efsd")]/span/text()').get()
                item['address'] = address.strip() if address else ''
            except:
                item['address'] = ''
            
            # Extract postal code
            if item['address']:
                postal_match = re.search(r'\b(\d{5})\b', item['address'])
                if postal_match:
                    item['postal_code'] = postal_match.group(1)
            
            # Extract website if available
            try:
                website = listing.css('a[data-value="Website"]::attr(href)').get()
                item['website'] = website if website else ''
            except:
                item['website'] = ''
            
            # Extract phone if available
            try:
                phone = listing.css('a[data-value="Phone"]::text').get()
                item['phone'] = phone.strip() if phone else ''
            except:
                item['phone'] = ''
            
            item['source'] = 'google_maps'
            item['city'] = self.location
            
            if item['name']:
                yield item
                items_scraped += 1
        
        self.logger.info(f"Scraped {items_scraped} items")
    
    def closed(self, reason):
        """Clean up when spider closes."""
        if self.driver:
            self.driver.quit()
            self.logger.info("Chrome driver closed")
