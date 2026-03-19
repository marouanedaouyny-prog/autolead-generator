import scrapy
from itemadapter import ItemAdapter
import csv
import json
from datetime import datetime


class LeadScraperPipeline:
    """Pipeline for processing scraped lead data."""

    def __init__(self):
        self.items = []

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        
        # Add scraped date
        if not adapter.get('scraped_date'):
            adapter['scraped_date'] = datetime.now().strftime('%Y-%m-%d')
        
        self.items.append(adapter.asdict())
        return item

    def close_spider(self, spider):
        """Save items to JSON file when spider closes."""
        if self.items:
            filename = f"{spider.name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.items, f, ensure_ascii=False, indent=2)
            spider.logger.info(f"Saved {len(self.items)} items to {filename}")


class DuplicatesPipeline:
    """Pipeline for removing duplicate entries."""

    def __init__(self):
        self.names_seen = set()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        name = adapter.get('name')
        
        if name in self.names_seen:
            spider.logger.debug(f"Duplicate item found: {name}")
            raise scrapy.exceptions.DropItem(f"Duplicate item found: {name}")
        
        self.names_seen.add(name)
        return item


class ValidationPipeline:
    """Pipeline for validating and cleaning item data."""

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        
        # Clean name
        if adapter.get('name'):
            adapter['name'] = adapter['name'].strip()
        
        # Clean address
        if adapter.get('address'):
            adapter['address'] = adapter['address'].strip()
        
        # Clean phone
        if adapter.get('phone'):
            adapter['phone'] = ''.join(c for c in adapter['phone'] if c.isdigit() or c == '+')
        
        # Clean rating
        if adapter.get('rating'):
            try:
                adapter['rating'] = float(adapter['rating'])
            except (ValueError, TypeError):
                adapter['rating'] = None
        
        return item
