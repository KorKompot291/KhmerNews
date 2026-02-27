import os
import requests
import logging
import dateparser
from bs4 import BeautifulSoup
from datetime import datetime, date
from typing import List, Dict

logger = logging.getLogger(__name__)


class NewsParser:
    def __init__(self, base_url: str):
        # Теперь base_url может быть списком ссылок из переменной TARGET_URLS
        target_urls_env = os.getenv("TARGET_URLS")
        if target_urls_env:
            self.urls = [url.strip() for url in target_urls_env.split(',')]
        else:
            self.urls = [base_url]

        self.timeout = 15
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    def _convert_khmer_numbers(self, text: str) -> str:
        """Переводит кхмерские цифры в арабские"""
        khmer_digits = {'០': '0', '១': '1', '២': '2', '៣': '3', '៤': '4', '៥': '5', '៦': '6', '៧': '7', '៨': '8',
                        '៩': '9'}
        for k, v in khmer_digits.items():
            text = text.replace(k, v)
        return text

    def parse_date(self, date_str: str) -> datetime:
        """Универсальный парсер даты (Кхмерский + Английский)"""
        if not date_str:
            return datetime.now()

        # Очищаем кхмерские цифры
        clean_date_str = self._convert_khmer_numbers(date_str)

        # Используем dateparser для магии распознавания языков
        dt = dateparser.parse(clean_date_str, languages=['km', 'en'])
        return dt if dt else datetime.now()

    def fetch_all_sources(self) -> List[Dict]:
        """Собирает новости со всех указанных разделов"""
        all_articles = []
        for url in self.urls:
            try:
                logger.info(f"Parsing source: {url}")
                articles = self.fetch(url)
                all_articles.extend(articles)
            except Exception as e:
                logger.error(f"Error parsing {url}: {e}")
        return all_articles

    def fetch(self, url: str) -> List[Dict]:
        response = requests.get(url, headers=self.headers, timeout=self.timeout)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        articles = []
        today = date.today()

        # Селекторы для Khmer Times (обычно там h2 или h3 внутри .в-content)
        for item in soup.select("article"):
            title_tag = item.select_one("h2, h3")
            link_tag = item.select_one("a")
            date_tag = item.select_one("time, .post-date, .entry-date")

            if not (title_tag and link_tag):
                continue

            # Парсим дату
            raw_date = date_tag.get_text(strip=True) if date_tag else ""
            published_at = self.parse_date(raw_date)

            # --- ФИЛЬТР: ТОЛЬКО ЗА СЕГОДНЯ ---
            if published_at.date() != today:
                continue

            title = title_tag.get_text(strip=True)
            article_url = link_tag["href"]
            if not article_url.startswith('http'):
                article_url = "https://www.khmertimeskh.com" + article_url

            articles.append({
                "title": title,
                "url": article_url,
                "published_at": published_at,
                "content": title  # Для анализа AI на первом этапе передаем заголовок как контент
            })

        return articles