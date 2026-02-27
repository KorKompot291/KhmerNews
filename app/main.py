from app.config.loader import load_config
from app.parser.news_parser import NewsParser
from app.scheduler.scheduler import ParserScheduler
from app.logging_config import setup_logging


def main():
    setup_logging()

    config = load_config()
    parser = NewsParser(config.base_url)

    scheduler = ParserScheduler(
        interval_minutes=config.interval_minutes,
        parser=parser
    )

    scheduler.start()


if __name__ == "__main__":
    main()