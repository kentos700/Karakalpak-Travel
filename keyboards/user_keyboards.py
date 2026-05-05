from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Достопримечательности")],
            [KeyboardButton(text="🗺 Туристические маршруты")],
            [KeyboardButton(text="🏛 История и культура")],
            [KeyboardButton(text="🏨 Гостиницы и проживание")],
            [KeyboardButton(text="🚌 Транспорт"), KeyboardButton(text="🌤 Погода")],
            [KeyboardButton(text="🤖 Задать вопрос AI")],
            [KeyboardButton(text="☎️ Экстренные контакты")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите раздел",
    )


def tourism_sections_keyboard(section: str) -> InlineKeyboardMarkup:
    mapping = {
        "attractions": [
            [InlineKeyboardButton(text="Список объектов", callback_data="list_attractions")],
            [InlineKeyboardButton(text="Музей Савицкого", callback_data="attraction:1")],
            [InlineKeyboardButton(text="Аральское море", callback_data="attraction:2")],
            [InlineKeyboardButton(text="Кладбище кораблей", callback_data="attraction:3")],
            [InlineKeyboardButton(text="Аяз-Кала", callback_data="attraction:4")],
        ],
        "routes": [
            [InlineKeyboardButton(text="Список маршрутов", callback_data="list_routes")],
            [InlineKeyboardButton(text="Исторический маршрут", callback_data="route:1")],
            [InlineKeyboardButton(text="Аральский маршрут", callback_data="route:2")],
        ],
        "history": [
            [InlineKeyboardButton(text="Материалы", callback_data="list_history")],
            [InlineKeyboardButton(text="Каракалпакская культура", callback_data="history:1")],
            [InlineKeyboardButton(text="Древние крепости", callback_data="history:2")],
        ],
        "hotels": [
            [InlineKeyboardButton(text="Список гостиниц", callback_data="list_hotels")],
            [InlineKeyboardButton(text="Jipek Joli", callback_data="hotel:1")],
            [InlineKeyboardButton(text="Ratmina", callback_data="hotel:2")],
        ],
        "transport": [
            [InlineKeyboardButton(text="Транспортная информация", callback_data="list_transport")],
            [InlineKeyboardButton(text="Как добраться до Нукуса", callback_data="transport:1")],
            [InlineKeyboardButton(text="Поездки в Муйнак", callback_data="transport:2")],
        ],
    }
    buttons = mapping.get(section, [])
    buttons.append([InlineKeyboardButton(text="Назад", callback_data="back_to_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def cities_weather_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Нукус", callback_data="weather:nukus")],
            [InlineKeyboardButton(text="Муйнак", callback_data="weather:muynak")],
            [InlineKeyboardButton(text="Ходжейли", callback_data="weather:khodjeyli")],
            [InlineKeyboardButton(text="Турткуль", callback_data="weather:turtkul")],
            [InlineKeyboardButton(text="Беруний", callback_data="weather:beruniy")],
            [InlineKeyboardButton(text="Кунград", callback_data="weather:kungrad")],
            [InlineKeyboardButton(text="Чимбай", callback_data="weather:chimbay")],
            [InlineKeyboardButton(text="Назад", callback_data="back_to_menu")],
        ]
    )


def ai_prompt_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✍️ Начать AI-диалог")],
            [KeyboardButton(text="📝 Выйти из AI-режима")],
            [KeyboardButton(text="🏠 Главное меню")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Напишите вопрос или выберите действие",
    )


def emergency_contacts_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Пожарная служба: 101", callback_data="noop")],
            [InlineKeyboardButton(text="Милиция: 102", callback_data="noop")],
            [InlineKeyboardButton(text="Скорая помощь: 103", callback_data="noop")],
            [InlineKeyboardButton(text="Газовая служба: 104", callback_data="noop")],
            [InlineKeyboardButton(text="Назад", callback_data="back_to_menu")],
        ]
    )


def back_inline_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Назад", callback_data="back_to_menu")]]
    )


def items_inline_keyboard(items: list[tuple[int, str]], prefix: str) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=title, callback_data=f"{prefix}:{item_id}")]
        for item_id, title in items
    ]
    rows.append([InlineKeyboardButton(text="Назад", callback_data="back_to_menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
