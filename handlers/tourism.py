from aiogram import F, Router
from aiogram.types import CallbackQuery, FSInputFile, Message

from database.crud import (
    get_all_attractions,
    get_all_hotels,
    get_all_history_items,
    get_all_routes,
    get_all_transport_items,
    get_attraction_by_id,
    get_hotel_by_id,
    get_history_item_by_id,
    get_route_by_id,
    get_transport_item_by_id,
)
from keyboards.user_keyboards import back_inline_keyboard, items_inline_keyboard
from services.maps_service import build_google_maps_link
from services.weather_service import WeatherService

router = Router()
weather_service = WeatherService()


def build_place_caption(title: str, description: str, address: str | None = None, maps_url: str | None = None) -> str:
    lines = [f"<b>{title}</b>", description]
    if address:
        lines.append(f"📌 Адрес: {address}")
    if maps_url:
        lines.append(f"🗺 <a href=\"{maps_url}\">Открыть на Google Maps</a>")
    return "\n\n".join(lines)


@router.callback_query(F.data == "list_attractions")
async def list_attractions(callback: CallbackQuery) -> None:
    attractions = await get_all_attractions()
    text = "Выберите достопримечательность из списка ниже."
    if callback.message:
        keyboard = items_inline_keyboard([(item.id, item.name) for item in attractions], "attraction")
        await callback.message.edit_text(f"<b>Достопримечательности</b>\n\n{text}", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("attraction:"))
async def show_attraction(callback: CallbackQuery) -> None:
    attraction_id = int(callback.data.split(":")[1])
    item = await get_attraction_by_id(attraction_id)
    if not item:
        await callback.answer("Объект не найден", show_alert=True)
        return

    maps_url = build_google_maps_link(item.latitude, item.longitude)
    caption = build_place_caption(item.name, item.description, item.location, maps_url)
    if callback.message:
        if item.image_path:
            photo = FSInputFile(item.image_path)
            await callback.message.answer_photo(photo=photo, caption=caption, reply_markup=back_inline_keyboard())
        else:
            await callback.message.answer(caption, reply_markup=back_inline_keyboard())
        if item.latitude and item.longitude:
            await callback.message.answer_location(item.latitude, item.longitude)
    await callback.answer()


@router.callback_query(F.data == "list_routes")
async def list_routes(callback: CallbackQuery) -> None:
    routes = await get_all_routes()
    text = "Выберите маршрут, чтобы увидеть описание и точку старта."
    if callback.message:
        keyboard = items_inline_keyboard([(item.id, item.name) for item in routes], "route")
        await callback.message.edit_text(f"<b>Туристические маршруты</b>\n\n{text}", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("route:"))
async def show_route(callback: CallbackQuery) -> None:
    route_id = int(callback.data.split(":")[1])
    item = await get_route_by_id(route_id)
    if not item:
        await callback.answer("Маршрут не найден", show_alert=True)
        return
    text = build_place_caption(item.name, item.description, item.start_point, item.map_url)
    if callback.message:
        await callback.message.answer(text, reply_markup=back_inline_keyboard())
    await callback.answer()


@router.callback_query(F.data == "list_history")
async def list_history(callback: CallbackQuery) -> None:
    items = await get_all_history_items()
    text = "Выберите материал по истории и культуре."
    if callback.message:
        keyboard = items_inline_keyboard([(item.id, item.title) for item in items], "history")
        await callback.message.edit_text(f"<b>История и культура</b>\n\n{text}", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("history:"))
async def show_history(callback: CallbackQuery) -> None:
    item_id = int(callback.data.split(":")[1])
    item = await get_history_item_by_id(item_id)
    if not item:
        await callback.answer("Материал не найден", show_alert=True)
        return
    if callback.message:
        await callback.message.answer(f"<b>{item.title}</b>\n\n{item.content}", reply_markup=back_inline_keyboard())
    await callback.answer()


@router.callback_query(F.data == "list_hotels")
async def list_hotels(callback: CallbackQuery) -> None:
    hotels = await get_all_hotels()
    text = "Выберите гостиницу, чтобы посмотреть краткую информацию."
    if callback.message:
        keyboard = items_inline_keyboard([(item.id, item.name) for item in hotels], "hotel")
        await callback.message.edit_text(f"<b>Гостиницы и проживание</b>\n\n{text}", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("hotel:"))
async def show_hotel(callback: CallbackQuery) -> None:
    item_id = int(callback.data.split(":")[1])
    item = await get_hotel_by_id(item_id)
    if not item:
        await callback.answer("Гостиница не найдена", show_alert=True)
        return
    text = build_place_caption(item.name, item.description, item.address, item.website)
    if item.phone:
        text += f"\n\n☎️ {item.phone}"
    if callback.message:
        await callback.message.answer(text, reply_markup=back_inline_keyboard())
    await callback.answer()


@router.callback_query(F.data == "list_transport")
async def list_transport(callback: CallbackQuery) -> None:
    items = await get_all_transport_items()
    text = "Выберите нужный раздел по транспорту."
    if callback.message:
        keyboard = items_inline_keyboard([(item.id, item.title) for item in items], "transport")
        await callback.message.edit_text(f"<b>Транспорт</b>\n\n{text}", reply_markup=keyboard)
    await callback.answer()


@router.callback_query(F.data.startswith("transport:"))
async def show_transport(callback: CallbackQuery) -> None:
    item_id = int(callback.data.split(":")[1])
    item = await get_transport_item_by_id(item_id)
    if not item:
        await callback.answer("Информация не найдена", show_alert=True)
        return
    if callback.message:
        await callback.message.answer(f"<b>{item.title}</b>\n\n{item.description}", reply_markup=back_inline_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("weather:"))
async def show_weather(callback: CallbackQuery) -> None:
    city = callback.data.split(":", 1)[1]
    result = await weather_service.get_current_weather(city)
    if callback.message:
        await callback.message.answer(result, reply_markup=back_inline_keyboard())
    await callback.answer()


@router.message(F.location)
async def ignore_location_message(message: Message) -> None:
    await message.answer("Спасибо. Геолокацию можно использовать для навигации, а координаты достопримечательностей я отправляю в карточках объектов.")
