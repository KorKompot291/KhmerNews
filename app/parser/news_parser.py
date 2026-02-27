import requests
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict


class NewsParser:

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.timeout = 10

    def fetch(self) -> List[Dict]:
        response = requests.get(self.base_url, timeout=self.timeout)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        articles = []

        # Селекторы адаптируются под конкретный сайт
        for item in soup.select("article"):
            title_tag = item.select_one("h2")
            link_tag = item.select_one("a")
            date_tag = item.select_one("time")

            if not (title_tag and link_tag and date_tag):
                continue

            title = title_tag.get_text(strip=True)
            url = link_tag["href"]
            published_at = datetime.fromisoformat(date_tag["datetime"])

            articles.append({
                "title": title,
                "url": url,
                "published_at": published_at,
                "content": None
            })

        return articles