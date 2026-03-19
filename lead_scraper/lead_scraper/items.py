import scrapy


class LeadItem(scrapy.Item):
    """Item for storing scraped lead data."""
    name = scrapy.Field()
    address = scrapy.Field()
    phone = scrapy.Field()
    website = scrapy.Field()
    email = scrapy.Field()
    rating = scrapy.Field()
    reviews = scrapy.Field()
    postal_code = scrapy.Field()
    city = scrapy.Field()
    country = scrapy.Field()
    source = scrapy.Field()
    scraped_date = scrapy.Field()
