import os
import yaml
from pathlib import Path


class Config:
    def __init__(self):
        # Сначала пробуем взять из переменных окружения (для Railway)
        # Если их нет — берем из YAML (для локальной разработки)
        self.base_url = os.getenv("BASE_URL")
        self.interval_minutes = int(os.getenv("INTERVAL_MINUTES", 60))


def load_config(path: str = "requirements.yaml") -> Config:
    config = Config()

    # Если переменные не заданы в системе, ищем в файле
    if not config.base_url:
        config_path = Path(__file__).parent.parent.parent / path
        if config_path.exists():
            with open(config_path, "r") as f:
                data = yaml.safe_load(f)
                config.base_url = data.get("base_url")
                config.interval_minutes = int(data.get("interval_minutes", 60))

    if not config.base_url:
        raise ValueError("BASE_URL is not set neither in Env nor in YAML")

    return config