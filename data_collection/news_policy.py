# data_collection/news_policy.py
import feedparser
import requests
from bs4 import BeautifulSoup
from loguru import logger
from datetime import datetime
import pandas as pd

class NewsPolicyCollector:
    def __init__(self):
        self.rss_feeds = [
            "http://www.gov.cn/rss/zcfw.xml",  # 国务院政策
            "http://rss.sina.com.cn/news/mroll/finance.xml",
            # 可继续添加农业农村部、发改委等RSS
        ]

    def fetch_rss_news(self, keywords: list[str] = None) -> pd.DataFrame:
        entries = []
        for feed_url in self.rss_feeds:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries:
                title = entry.title
                link = entry.link
                published = entry.get('published_parsed') or entry.get('updated_parsed')
                if published:
                    pub_date = datetime(*published[:6])
                else:
                    pub_date = datetime.now()

                if keywords and not any(k in title for k in keywords):
                    continue

                entries.append({
                    'title': title,
                    'link': link,
                    'published': pub_date,
                    'source': feed.feed.get('title', 'Unknown')
                })
        return pd.DataFrame(entries)