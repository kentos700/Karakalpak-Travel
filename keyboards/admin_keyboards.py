from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


ADMIN_CANCEL_TEXT = "❌ Отмена"


def admin_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Добавить достопримечательность")],
            [KeyboardButton(text="✏️ Изменить достопримечательность")],
            [KeyboardButton(text="🗑 Удалить достопримечательность")],
            [KeyboardButton(text="➕ Добавить маршрут")],
            [KeyboardButton(text="✏️ Изменить маршрут")],
            [KeyboardButton(text="🗑 Удалить маршрут")],
            [KeyboardButton(text="📊 Статистика")],
            [KeyboardButton(text="🔥 Популярные вопросы")],
            [KeyboardButton(text="🏠 Главное меню")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите админ-действие",
    )


def admin_cancel_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=ADMIN_CANCEL_TEXT)],
            [KeyboardButton(text="🏠 Главное меню")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Введите данные или отмените действие",
    )
