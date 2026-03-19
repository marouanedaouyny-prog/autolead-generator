# Scrapy settings for lead_scraper project

BOT_NAME = "lead_scraper"

SPIDER_MODULES = ["lead_scraper.spiders"]
NEWSPIDER_MODULE = "lead_scraper.spiders"

# Crawl responsibly by identifying yourself (and your website) on the user-agent
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Obey robots.txt rules
ROBOTSTXT_OBEY = True

# Configure maximum concurrent requests performed by Scrapy
CONCURRENT_REQUESTS = 1

# Configure a delay for requests for the same website (avoid rate limiting)
DOWNLOAD_DELAY = 2

# The download delay setting will honor only one of:
#CONCURRENT_REQUESTS_PER_DOMAIN = 1
#CONCURRENT_REQUESTS_PER_IP = 1

# Disable cookies (enabled by default)
#COOKIES_ENABLED = False

# Disable Telnet Console (enabled by default)
#TELNETCONSOLE_ENABLED = False

# Override the default request headers:
DEFAULT_REQUEST_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}

# Enable or disable spider middlewares
#SPIDER_MIDDLEWARES = {
#    "lead_scraper.middlewares.LeadScraperSpiderMiddleware": 543,
#}

# Enable or disable downloader middlewares
#DOWNLOADER_MIDDLEWARES = {
#    "lead_scraper.middlewares.LeadScraperDownloaderMiddleware": 543,
#}

# Enable or disable pipelines
ITEM_PIPELINES = {
    "lead_scraper.pipelines.ValidationPipeline": 100,
    "lead_scraper.pipelines.DuplicatesPipeline": 200,
    "lead_scraper.pipelines.LeadScraperPipeline": 300,
}

# Enable and configure the AutoThrottle extension (autothrottle)
AUTOTHROTTLE_ENABLED = True
# The initial download delay
AUTOTHROTTLE_START_DELAY = 2
# The maximum download delay to be set in case of high latencies
AUTOTHROTTLE_MAX_DELAY = 10
# The average number of requests Scrapy should be sending in parallel to
# each remote server
#AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
# Enable showing throttling stats for every response received:
AUTOTHROTTLE_DEBUG = False

# Enable or disable stats collection
#STATS_ENABLED = True
#STATS_DUMP = False

# Log settings
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s [%(name)s] %(levelname)s: %(message)s"
LOG_DATEFORMAT = "%Y-%m-%d %H:%M:%S"

# Close spider after some items (for testing)
# CLOSESPIDER_ITEMCOUNT = 50

# Enable Rotating Proxy Middleware (if using proxies)
# ROTATING_PROXY_LIST = []
# ROTATING_PROXY_LOGSTATS = True
