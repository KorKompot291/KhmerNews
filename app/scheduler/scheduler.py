import logging
from apscheduler.schedulers.blocking import BlockingScheduler
from app.db.repository import ArticleRepository, LogRepository


class ParserScheduler:

    def __init__(self, interval_minutes: int, parser):
        self.scheduler = BlockingScheduler()
        self.interval = interval_minutes
        self.parser = parser

    def start(self):
        self.scheduler.add_job(
            self.run,
            "interval",
            minutes=self.interval,
            max_instances=1,
            coalesce=True
        )
        self.scheduler.start()

    def run(self):
        try:
            articles = self.parser.fetch()
            for article in articles:
                ArticleRepository.save_article(**article)

            logging.info(f"Processed {len(articles)} articles")
        except Exception as e:
            logging.exception("Parser failed")
            LogRepository.save_log("ERROR", str(e))