from typing import Optional
from datetime import datetime
from .connection import get_connection


class ArticleRepository:

    @staticmethod
    def save_article(
        title: str,
        published_at: datetime,
        url: str,
        content: Optional[str] = None
    ) -> None:
        query = """
        INSERT INTO articles (title, published_at, url, content)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (url) DO NOTHING;
        """

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (title, published_at, url, content))
            conn.commit()


class LogRepository:

    @staticmethod
    def save_log(level: str, message: str) -> None:
        query = """
        INSERT INTO parser_logs (level, message)
        VALUES (%s, %s);
        """

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (level, message))
            conn.commit()