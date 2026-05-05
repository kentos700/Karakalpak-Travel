import logging

import google.generativeai as genai

from config import settings

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """
Ты AI-консультант по туризму в Республике Каракалпакстан.
Отвечай только по туристической теме: достопримечательности, маршруты, история, культура, транспорт, гостиницы, погода, кухня, советы путешественникам и безопасность.
Поддерживай русский, узбекский и каракалпакский языки, стараясь отвечать на языке вопроса.
Если вопрос не связан с туризмом или Каракалпакстаном, вежливо объясни, что ты специализируешься на туристической информации по Каракалпакстану, и предложи задать туристический вопрос.
Ответы должны быть полезными, точными, компактными и дружелюбными.
""".strip()


class GeminiService:
    def __init__(self) -> None:
        self.model_name = settings.gemini_model
        self.enabled = bool(settings.gemini_api_key)
        if self.enabled:
            genai.configure(api_key=settings.gemini_api_key)

    async def generate_tourism_answer(self, user_question: str) -> str:
        if not self.enabled:
            return (
                "Gemini API пока не настроен. Добавьте `GEMINI_API_KEY` в `.env`, "
                "и AI-консультант начнет отвечать на вопросы о Каракалпакстане."
            )

        try:
            model = genai.GenerativeModel(self.model_name)
            response = model.generate_content(
                [
                    {"role": "user", "parts": [SYSTEM_PROMPT]},
                    {"role": "user", "parts": [user_question]},
                ]
            )
            text = getattr(response, "text", "") or ""
            if text.strip():
                return text.strip()
        except Exception as exc:  # noqa: BLE001
            logger.exception("Gemini request failed: %s", exc)
            raise

        return "Не удалось сформировать ответ. Попробуйте уточнить вопрос о туризме в Каракалпакстане."
