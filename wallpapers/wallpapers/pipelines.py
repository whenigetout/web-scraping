# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import sqlite3


class WallpapersPipeline:
    def process_item(self, item, spider):
        return item


class SQLitePipeline:
    def open_spider(self, spider):
        # Create or open DB
        self.conn = sqlite3.connect("wpw.db")
        self.cur = self.conn.cursor()

        # Create table
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS wallpapers_webarchive (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE
            )
        """)
        self.conn.commit()

    def process_item(self, item, spider):
        try:
            self.cur.execute(
                "INSERT OR IGNORE INTO wallpapers_webarchive (url) VALUES (?)",
                (item["url"],)
            )
            self.conn.commit()
        except Exception as e:
            spider.logger.error(f"DB Insert failed: {e}")

        return item  # must return item (Scrapy requirement)
    
    def close_spider(self, spider):
        self.conn.close()
