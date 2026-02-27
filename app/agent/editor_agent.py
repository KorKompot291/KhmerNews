import os
import httpx
import logging
from app.db.connection import get_connection

logger = logging.getLogger(__name__)


class EditorAgent:
    def __init__(self):
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"

    def get_new_articles(self):
        """Выбирает статьи, для которых нет записи в article_analysis"""
        query = """
        SELECT a.id, a.title, a.content, a.url 
        FROM articles a
        LEFT JOIN article_analysis aa ON a.id = aa.article_id
        WHERE aa.article_id IS NULL
        LIMIT 5; 
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                return cur.fetchall()

    def analyze_article(self, title, content):
        """Запрос к OpenRouter для фильтрации и перевода"""
        prompt = f"""
        Ты — редактор новостного канала о городе Сием Рип (Камбоджа). 
        ВАЖНО: Исходный текст может быть на КХМЕРСКОМ или английском языке. 
        Пойми суть, определи релевантность и переведи на РУССКИЙ.
        Твоя задача: проанализировать новость и решить, подходит ли она жителям.

        Критерии выбора:
        - Погода, природные явления, наводнения.
        - Фестивали, праздники, культурные события в Сием Рипе.
        - Дни рождения королей, государственные праздники Камбоджи.
        - Официальные мероприятия посольств.

        Текст новости:
        Заголовок: {title}
        Контент: {content}

        Ответь строго в формате JSON:
        {{
          "is_relevant": true/false,
          "title_ru": "Переведенный заголовок",
          "summary_ru": "Краткий пост на русском для Телеграм (3-5 предложений) с эмодзи",
          "tags": ["#СиемРип", "#Погода", "..."]
        }}
        """

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "HTTP-Referer": "https://railway.app",  # Обязательно для OpenRouter
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}
        }

        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.post(self.base_url, headers=headers, json=data)
                return response.json()['choices'][0]['message']['content']
        except Exception as e:
            logger.error(f"Error calling OpenRouter: {e}")
            return None

    def save_analysis(self, article_id, analysis_json):
        """Сохраняет результат в таблицу article_analysis"""
        import json
        data = json.loads(analysis_json)

        query = """
        INSERT INTO article_analysis (article_id, summary_ru, is_relevant, review_status)
        VALUES (%s, %s, %s, 'pending')
        ON CONFLICT (article_id) DO NOTHING;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (article_id, data['summary_ru'], data['is_relevant']))
            conn.commit()

    def run(self):
        articles = self.get_new_articles()
        for art in articles:
            logger.info(f"Analyzing article: {art['title']}")
            analysis = self.analyze_article(art['title'], art['content'])
            if analysis:
                self.save_analysis(art['id'], analysis)