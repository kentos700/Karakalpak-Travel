import logging

from aiogram import F, Router
from aiogram.types import Message

from database.crud import create_query_history, is_ai_mode_enabled, set_ai_mode
from keyboards.user_keyboards import main_menu_keyboard
from services.gemini_service import GeminiService

router = Router()
logger = logging.getLogger(__name__)

gemini_service = GeminiService()


@router.message(F.text == "📝 Выйти из AI-режима")
async def disable_ai_mode(message: Message) -> None:
    if message.from_user:
        await set_ai_mode(message.from_user.id, False)
    await message.answer(
        "AI-режим выключен. Возвращайтесь в любое время через кнопку «Задать вопрос AI».",
        reply_markup=main_menu_keyboard(),
    )


@router.message(F.text == "✍️ Начать AI-диалог")
async def enable_ai_mode(message: Message) -> None:
    if message.from_user:
        await set_ai_mode(message.from_user.id, True)
    await message.answer("AI-режим активирован. Напишите свой вопрос о путешествии по Каракалпакстану.")


@router.message(F.text & ~F.text.startswith("/"))
async def handle_ai_questions(message: Message) -> None:
    if not message.from_user or not message.text:
        return

    ai_mode = await is_ai_mode_enabled(message.from_user.id)
    if not ai_mode:
        return

    try:
        answer = await gemini_service.generate_tourism_answer(message.text)
        await create_query_history(
            telegram_id=message.from_user.id,
            question=message.text,
            answer=answer,
            source="gemini",
        )
        await message.answer(answer)
    except Exception as exc:  # noqa: BLE001
        logger.exception("AI answer failed: %s", exc)
        await message.answer(
            "Не удалось получить ответ от AI-сервиса. Попробуйте повторить запрос чуть позже."
        )
