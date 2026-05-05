from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from keyboards.user_keyboards import (
    ai_prompt_keyboard,
    cities_weather_keyboard,
    emergency_contacts_keyboard,
    tourism_sections_keyboard,
)

router = Router()


@router.message(F.text == "📍 Достопримечательности")
async def attractions_menu(message: Message) -> None:
    await message.answer(
        "Выберите объект, чтобы получить описание, фото, координаты и ссылку на карту.",
        reply_markup=tourism_sections_keyboard("attractions"),
    )


@router.message(F.text == "🗺 Туристические маршруты")
async def routes_menu(message: Message) -> None:
    await message.answer(
        "Подберите маршрут по интересам: культурный, исторический или природный.",
        reply_markup=tourism_sections_keyboard("routes"),
    )


@router.message(F.text == "🏛 История и культура")
async def history_menu(message: Message) -> None:
    await message.answer(
        "Откройте материалы по культуре, истории и традициям Каракалпакстана.",
        reply_markup=tourism_sections_keyboard("history"),
    )


@router.message(F.text == "🏨 Гостиницы и проживание")
async def hotels_menu(message: Message) -> None:
    await message.answer(
        "Ниже доступны варианты проживания с кратким описанием и контактами.",
        reply_markup=tourism_sections_keyboard("hotels"),
    )


@router.message(F.text == "🚌 Транспорт")
async def transport_menu(message: Message) -> None:
    await message.answer(
        "Здесь собрана информация о перемещении между городами и туристическими зонами.",
        reply_markup=tourism_sections_keyboard("transport"),
    )


@router.message(F.text == "🌤 Погода")
async def weather_menu(message: Message) -> None:
    await message.answer(
        "Выберите город или район, чтобы получить актуальную погоду.",
        reply_markup=cities_weather_keyboard(),
    )


@router.message(F.text == "🤖 Задать вопрос AI")
async def ai_menu(message: Message) -> None:
    await message.answer(
        "Напишите вопрос на русском, узбекском или каракалпакском языке. "
        "Я отвечу только по туристической теме Каракалпакстана.",
        reply_markup=ai_prompt_keyboard(),
    )


@router.message(F.text == "☎️ Экстренные контакты")
async def emergency_menu(message: Message) -> None:
    await message.answer(
        "Полезные телефоны для туристов:",
        reply_markup=emergency_contacts_keyboard(),
    )


@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery) -> None:
    if callback.message:
        await callback.message.edit_text(
            "Главное меню доступно на клавиатуре ниже. Выберите раздел.",
        )
    await callback.answer()


@router.callback_query(F.data == "noop")
async def noop_callback(callback: CallbackQuery) -> None:
    await callback.answer()
