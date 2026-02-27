from app.config.loader import load_config
from app.parser.news_parser import NewsParser
from app.scheduler.scheduler import ParserScheduler
from app.logging_config import setup_logging
from app.agent.editor_agent import EditorAgent  # Импорт уже на месте


def main():
    setup_logging()

    config = load_config()
    parser = NewsParser(config.base_url)

    # 1. Создаем экземпляр агента
    agent = EditorAgent()

    # 2. Инициализируем планировщик
    # Мы передаем и парсер, и агента
    scheduler = ParserScheduler(
        interval_minutes=config.interval_minutes,
        parser=parser
    )

    # 3. Добавляем задачу для агента в APScheduler (внутри объекта scheduler)
    # Агент будет запускаться сразу после старта и далее каждые N минут
    scheduler.scheduler.add_job(
        agent.run,
        'interval',
        minutes=config.interval_minutes,  # можно поставить другое число, например 15
        id='editor_agent_job'
    )

    # 4. Запускаем всё
    scheduler.start()


if __name__ == "__main__":
    main()