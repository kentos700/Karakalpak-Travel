from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from database.crud import get_or_create_user
from keyboards.user_keyboards import main_menu_keyboard

router = Router()


WELCOME_TEXT = """
Assalawma aleykum, xosh kelipsiz!

Я ваш туристический AI-помощник по Республике Каракалпакстан.
Здесь можно узнать о достопримечательностях, маршрутах, истории, гостиницах, транспорте, погоде и экстренных контактах.

Выберите нужный раздел в меню ниже.
""".strip()


@router.message(CommandStart())
@router.message(F.text == "🏠 Главное меню")
async def cmd_start(message: Message) -> None:
    if message.from_user:
        await get_or_create_user(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
            language_code=message.from_user.language_code,
        )
    await message.answer(WELCOME_TEXT, reply_markup=main_menu_keyboard())
