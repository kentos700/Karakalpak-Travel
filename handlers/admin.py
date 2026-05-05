from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from config import settings
from database.crud import (
    add_attraction,
    add_route,
    delete_attraction,
    delete_route,
    get_all_attractions,
    get_all_routes,
    get_attraction_by_id,
    get_popular_questions,
    get_route_by_id,
    get_users_count,
    update_attraction,
    update_route,
)
from keyboards.admin_keyboards import ADMIN_CANCEL_TEXT, admin_cancel_keyboard, admin_menu_keyboard

router = Router()


class AttractionCreateStates(StatesGroup):
    name = State()
    description = State()
    location = State()
    latitude = State()
    longitude = State()
    website = State()
    image_path = State()


class AttractionEditStates(StatesGroup):
    item_id = State()
    name = State()
    description = State()
    location = State()
    latitude = State()
    longitude = State()
    website = State()
    image_path = State()


class AttractionDeleteStates(StatesGroup):
    item_id = State()
    confirm = State()


class RouteCreateStates(StatesGroup):
    name = State()
    description = State()
    start_point = State()
    duration = State()
    map_url = State()


class RouteEditStates(StatesGroup):
    item_id = State()
    name = State()
    description = State()
    start_point = State()
    duration = State()
    map_url = State()


class RouteDeleteStates(StatesGroup):
    item_id = State()
    confirm = State()


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_id_list


def has_admin_access(message: Message) -> bool:
    return bool(message.from_user and is_admin(message.from_user.id))


def normalize_optional_text(value: str) -> str | None:
    text = value.strip()
    if text.lower() in {"-", "нет", "none", "skip", "пропустить"}:
        return None
    return text


def parse_float(value: str) -> float:
    return float(value.replace(",", ".").strip())


async def build_attractions_list() -> str:
    attractions = await get_all_attractions()
    if not attractions:
        return "Список достопримечательностей пока пуст."
    return "\n".join([f"{item.id}. {item.name}" for item in attractions])


async def build_routes_list() -> str:
    routes = await get_all_routes()
    if not routes:
        return "Список маршрутов пока пуст."
    return "\n".join([f"{item.id}. {item.name}" for item in routes])


async def show_admin_menu(message: Message) -> None:
    await message.answer("Админ-панель открыта. Выберите действие.", reply_markup=admin_menu_keyboard())


@router.message(Command("admin"))
async def admin_panel(message: Message, state: FSMContext) -> None:
    if not has_admin_access(message):
        await message.answer("У вас нет доступа к админ-панели.")
        return
    await state.clear()
    await show_admin_menu(message)


@router.message(Command("myid"))
async def show_my_id(message: Message) -> None:
    if not message.from_user:
        await message.answer("Не удалось определить пользователя.")
        return
    await message.answer(
        f"Ваш Telegram ID: <code>{message.from_user.id}</code>\n"
        f"ADMIN_IDS в боте: <code>{settings.admin_ids}</code>\n"
        f"Доступ к админке: <b>{'да' if is_admin(message.from_user.id) else 'нет'}</b>"
    )


@router.message(Command("cancel"))
@router.message(F.text == ADMIN_CANCEL_TEXT)
async def cancel_action(message: Message, state: FSMContext) -> None:
    if not has_admin_access(message):
        return
    await state.clear()
    await message.answer("Текущее действие отменено.", reply_markup=admin_menu_keyboard())


@router.message(Command("stats"))
@router.message(F.text == "📊 Статистика")
async def admin_stats(message: Message) -> None:
    if not has_admin_access(message):
        return
    total_users = await get_users_count()
    await message.answer(f"Всего зарегистрированных пользователей: {total_users}")


@router.message(Command("popular"))
@router.message(F.text == "🔥 Популярные вопросы")
async def admin_popular(message: Message) -> None:
    if not has_admin_access(message):
        return
    items = await get_popular_questions()
    if not items:
        await message.answer("История запросов пока пуста.")
        return
    text = "\n".join([f"• {question} ({count})" for question, count in items])
    await message.answer(f"<b>Популярные вопросы</b>\n\n{text}")


@router.message(F.text == "➕ Добавить достопримечательность")
async def start_add_attraction(message: Message, state: FSMContext) -> None:
    if not has_admin_access(message):
        return
    await state.clear()
    await state.set_state(AttractionCreateStates.name)
    await message.answer("Введите название достопримечательности.", reply_markup=admin_cancel_keyboard())


@router.message(AttractionCreateStates.name)
async def attraction_create_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=(message.text or "").strip())
    await state.set_state(AttractionCreateStates.description)
    await message.answer("Введите описание.")


@router.message(AttractionCreateStates.description)
async def attraction_create_description(message: Message, state: FSMContext) -> None:
    await state.update_data(description=(message.text or "").strip())
    await state.set_state(AttractionCreateStates.location)
    await message.answer("Введите локацию или район.")


@router.message(AttractionCreateStates.location)
async def attraction_create_location(message: Message, state: FSMContext) -> None:
    await state.update_data(location=normalize_optional_text(message.text or ""))
    await state.set_state(AttractionCreateStates.latitude)
    await message.answer("Введите широту, например `42.4736`.")


@router.message(AttractionCreateStates.latitude)
async def attraction_create_latitude(message: Message, state: FSMContext) -> None:
    try:
        latitude = parse_float(message.text or "")
    except ValueError:
        await message.answer("Введите корректную широту, например `42.4736`.")
        return
    await state.update_data(latitude=latitude)
    await state.set_state(AttractionCreateStates.longitude)
    await message.answer("Введите долготу, например `59.6103`.")


@router.message(AttractionCreateStates.longitude)
async def attraction_create_longitude(message: Message, state: FSMContext) -> None:
    try:
        longitude = parse_float(message.text or "")
    except ValueError:
        await message.answer("Введите корректную долготу, например `59.6103`.")
        return
    await state.update_data(longitude=longitude)
    await state.set_state(AttractionCreateStates.website)
    await message.answer("Введите сайт или `-`, если сайта нет.")


@router.message(AttractionCreateStates.website)
async def attraction_create_website(message: Message, state: FSMContext) -> None:
    await state.update_data(website=normalize_optional_text(message.text or ""))
    await state.set_state(AttractionCreateStates.image_path)
    await message.answer("Введите путь к изображению или `-`, если пока без изображения.")


@router.message(AttractionCreateStates.image_path)
async def attraction_create_image_path(message: Message, state: FSMContext) -> None:
    await state.update_data(image_path=normalize_optional_text(message.text or ""))
    data = await state.get_data()
    item = await add_attraction(**data)
    await state.clear()
    await message.answer(f"Достопримечательность «{item.name}» добавлена.", reply_markup=admin_menu_keyboard())


@router.message(F.text == "✏️ Изменить достопримечательность")
async def start_edit_attraction(message: Message, state: FSMContext) -> None:
    if not has_admin_access(message):
        return
    await state.clear()
    await state.set_state(AttractionEditStates.item_id)
    listing = await build_attractions_list()
    await message.answer(f"Введите ID достопримечательности для редактирования:\n\n{listing}", reply_markup=admin_cancel_keyboard())


@router.message(AttractionEditStates.item_id)
async def attraction_edit_pick_id(message: Message, state: FSMContext) -> None:
    try:
        item_id = int((message.text or "").strip())
    except ValueError:
        await message.answer("Введите числовой ID из списка.")
        return
    item = await get_attraction_by_id(item_id)
    if not item:
        await message.answer("Достопримечательность с таким ID не найдена.")
        return
    await state.update_data(item_id=item_id)
    await state.set_state(AttractionEditStates.name)
    await message.answer(f"Введите новое название или `skip`.\nСейчас: {item.name}")


@router.message(AttractionEditStates.name)
async def attraction_edit_name(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_attraction_by_id(data["item_id"])
    name = item.name if (message.text or "").strip().lower() == "skip" else (message.text or "").strip()
    await state.update_data(name=name)
    await state.set_state(AttractionEditStates.description)
    await message.answer(f"Введите новое описание или `skip`.\nСейчас: {item.description}")


@router.message(AttractionEditStates.description)
async def attraction_edit_description(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_attraction_by_id(data["item_id"])
    description = item.description if (message.text or "").strip().lower() == "skip" else (message.text or "").strip()
    await state.update_data(description=description)
    await state.set_state(AttractionEditStates.location)
    await message.answer(f"Введите новую локацию, `-` для очистки или `skip`.\nСейчас: {item.location or 'не указана'}")


@router.message(AttractionEditStates.location)
async def attraction_edit_location(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_attraction_by_id(data["item_id"])
    raw = (message.text or "").strip().lower()
    location = item.location if raw == "skip" else normalize_optional_text(message.text or "")
    await state.update_data(location=location)
    await state.set_state(AttractionEditStates.latitude)
    await message.answer(f"Введите новую широту или `skip`.\nСейчас: {item.latitude}")


@router.message(AttractionEditStates.latitude)
async def attraction_edit_latitude(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_attraction_by_id(data["item_id"])
    raw = (message.text or "").strip().lower()
    if raw == "skip":
        latitude = item.latitude
    else:
        try:
            latitude = parse_float(message.text or "")
        except ValueError:
            await message.answer("Введите корректную широту или `skip`.")
            return
    await state.update_data(latitude=latitude)
    await state.set_state(AttractionEditStates.longitude)
    await message.answer(f"Введите новую долготу или `skip`.\nСейчас: {item.longitude}")


@router.message(AttractionEditStates.longitude)
async def attraction_edit_longitude(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_attraction_by_id(data["item_id"])
    raw = (message.text or "").strip().lower()
    if raw == "skip":
        longitude = item.longitude
    else:
        try:
            longitude = parse_float(message.text or "")
        except ValueError:
            await message.answer("Введите корректную долготу или `skip`.")
            return
    await state.update_data(longitude=longitude)
    await state.set_state(AttractionEditStates.website)
    await message.answer(f"Введите новый сайт, `-` для очистки или `skip`.\nСейчас: {item.website or 'не указан'}")


@router.message(AttractionEditStates.website)
async def attraction_edit_website(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_attraction_by_id(data["item_id"])
    raw = (message.text or "").strip().lower()
    website = item.website if raw == "skip" else normalize_optional_text(message.text or "")
    await state.update_data(website=website)
    await state.set_state(AttractionEditStates.image_path)
    await message.answer(f"Введите новый путь к изображению, `-` для очистки или `skip`.\nСейчас: {item.image_path or 'не указан'}")


@router.message(AttractionEditStates.image_path)
async def attraction_edit_image_path(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_attraction_by_id(data["item_id"])
    raw = (message.text or "").strip().lower()
    image_path = item.image_path if raw == "skip" else normalize_optional_text(message.text or "")
    await update_attraction(
        data["item_id"],
        name=data["name"],
        description=data["description"],
        location=data["location"],
        latitude=data["latitude"],
        longitude=data["longitude"],
        website=data["website"],
        image_path=image_path,
    )
    await state.clear()
    await message.answer("Достопримечательность обновлена.", reply_markup=admin_menu_keyboard())


@router.message(F.text == "🗑 Удалить достопримечательность")
async def start_delete_attraction(message: Message, state: FSMContext) -> None:
    if not has_admin_access(message):
        return
    await state.clear()
    await state.set_state(AttractionDeleteStates.item_id)
    listing = await build_attractions_list()
    await message.answer(f"Введите ID достопримечательности для удаления:\n\n{listing}", reply_markup=admin_cancel_keyboard())


@router.message(AttractionDeleteStates.item_id)
async def attraction_delete_pick_id(message: Message, state: FSMContext) -> None:
    try:
        item_id = int((message.text or "").strip())
    except ValueError:
        await message.answer("Введите числовой ID из списка.")
        return
    item = await get_attraction_by_id(item_id)
    if not item:
        await message.answer("Достопримечательность с таким ID не найдена.")
        return
    await state.update_data(item_id=item_id)
    await state.set_state(AttractionDeleteStates.confirm)
    await message.answer(f"Напишите `DELETE`, чтобы удалить «{item.name}».")


@router.message(AttractionDeleteStates.confirm)
async def attraction_delete_confirm(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip() != "DELETE":
        await message.answer("Для удаления нужно ввести `DELETE`.")
        return
    data = await state.get_data()
    deleted = await delete_attraction(data["item_id"])
    await state.clear()
    await message.answer("Достопримечательность удалена." if deleted else "Удаление не выполнено.", reply_markup=admin_menu_keyboard())


@router.message(F.text == "➕ Добавить маршрут")
async def start_add_route(message: Message, state: FSMContext) -> None:
    if not has_admin_access(message):
        return
    await state.clear()
    await state.set_state(RouteCreateStates.name)
    await message.answer("Введите название маршрута.", reply_markup=admin_cancel_keyboard())


@router.message(RouteCreateStates.name)
async def route_create_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=(message.text or "").strip())
    await state.set_state(RouteCreateStates.description)
    await message.answer("Введите описание маршрута.")


@router.message(RouteCreateStates.description)
async def route_create_description(message: Message, state: FSMContext) -> None:
    await state.update_data(description=(message.text or "").strip())
    await state.set_state(RouteCreateStates.start_point)
    await message.answer("Введите точку старта или `-`.")


@router.message(RouteCreateStates.start_point)
async def route_create_start_point(message: Message, state: FSMContext) -> None:
    await state.update_data(start_point=normalize_optional_text(message.text or ""))
    await state.set_state(RouteCreateStates.duration)
    await message.answer("Введите длительность маршрута или `-`.")


@router.message(RouteCreateStates.duration)
async def route_create_duration(message: Message, state: FSMContext) -> None:
    await state.update_data(duration=normalize_optional_text(message.text or ""))
    await state.set_state(RouteCreateStates.map_url)
    await message.answer("Введите ссылку на карту или `-`.")


@router.message(RouteCreateStates.map_url)
async def route_create_map_url(message: Message, state: FSMContext) -> None:
    await state.update_data(map_url=normalize_optional_text(message.text or ""))
    data = await state.get_data()
    item = await add_route(**data)
    await state.clear()
    await message.answer(f"Маршрут «{item.name}» добавлен.", reply_markup=admin_menu_keyboard())


@router.message(F.text == "✏️ Изменить маршрут")
async def start_edit_route(message: Message, state: FSMContext) -> None:
    if not has_admin_access(message):
        return
    await state.clear()
    await state.set_state(RouteEditStates.item_id)
    listing = await build_routes_list()
    await message.answer(f"Введите ID маршрута для редактирования:\n\n{listing}", reply_markup=admin_cancel_keyboard())


@router.message(RouteEditStates.item_id)
async def route_edit_pick_id(message: Message, state: FSMContext) -> None:
    try:
        item_id = int((message.text or "").strip())
    except ValueError:
        await message.answer("Введите числовой ID из списка.")
        return
    item = await get_route_by_id(item_id)
    if not item:
        await message.answer("Маршрут с таким ID не найден.")
        return
    await state.update_data(item_id=item_id)
    await state.set_state(RouteEditStates.name)
    await message.answer(f"Введите новое название или `skip`.\nСейчас: {item.name}")


@router.message(RouteEditStates.name)
async def route_edit_name(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_route_by_id(data["item_id"])
    name = item.name if (message.text or "").strip().lower() == "skip" else (message.text or "").strip()
    await state.update_data(name=name)
    await state.set_state(RouteEditStates.description)
    await message.answer(f"Введите новое описание или `skip`.\nСейчас: {item.description}")


@router.message(RouteEditStates.description)
async def route_edit_description(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_route_by_id(data["item_id"])
    description = item.description if (message.text or "").strip().lower() == "skip" else (message.text or "").strip()
    await state.update_data(description=description)
    await state.set_state(RouteEditStates.start_point)
    await message.answer(f"Введите новую точку старта, `-` для очистки или `skip`.\nСейчас: {item.start_point or 'не указана'}")


@router.message(RouteEditStates.start_point)
async def route_edit_start_point(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_route_by_id(data["item_id"])
    raw = (message.text or "").strip().lower()
    start_point = item.start_point if raw == "skip" else normalize_optional_text(message.text or "")
    await state.update_data(start_point=start_point)
    await state.set_state(RouteEditStates.duration)
    await message.answer(f"Введите новую длительность, `-` для очистки или `skip`.\nСейчас: {item.duration or 'не указана'}")


@router.message(RouteEditStates.duration)
async def route_edit_duration(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_route_by_id(data["item_id"])
    raw = (message.text or "").strip().lower()
    duration = item.duration if raw == "skip" else normalize_optional_text(message.text or "")
    await state.update_data(duration=duration)
    await state.set_state(RouteEditStates.map_url)
    await message.answer(f"Введите новую ссылку на карту, `-` для очистки или `skip`.\nСейчас: {item.map_url or 'не указана'}")


@router.message(RouteEditStates.map_url)
async def route_edit_map_url(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item = await get_route_by_id(data["item_id"])
    raw = (message.text or "").strip().lower()
    map_url = item.map_url if raw == "skip" else normalize_optional_text(message.text or "")
    await update_route(
        data["item_id"],
        name=data["name"],
        description=data["description"],
        start_point=data["start_point"],
        duration=data["duration"],
        map_url=map_url,
    )
    await state.clear()
    await message.answer("Маршрут обновлен.", reply_markup=admin_menu_keyboard())


@router.message(F.text == "🗑 Удалить маршрут")
async def start_delete_route(message: Message, state: FSMContext) -> None:
    if not has_admin_access(message):
        return
    await state.clear()
    await state.set_state(RouteDeleteStates.item_id)
    listing = await build_routes_list()
    await message.answer(f"Введите ID маршрута для удаления:\n\n{listing}", reply_markup=admin_cancel_keyboard())


@router.message(RouteDeleteStates.item_id)
async def route_delete_pick_id(message: Message, state: FSMContext) -> None:
    try:
        item_id = int((message.text or "").strip())
    except ValueError:
        await message.answer("Введите числовой ID из списка.")
        return
    item = await get_route_by_id(item_id)
    if not item:
        await message.answer("Маршрут с таким ID не найден.")
        return
    await state.update_data(item_id=item_id)
    await state.set_state(RouteDeleteStates.confirm)
    await message.answer(f"Напишите `DELETE`, чтобы удалить маршрут «{item.name}».")


@router.message(RouteDeleteStates.confirm)
async def route_delete_confirm(message: Message, state: FSMContext) -> None:
    if (message.text or "").strip() != "DELETE":
        await message.answer("Для удаления нужно ввести `DELETE`.")
        return
    data = await state.get_data()
    deleted = await delete_route(data["item_id"])
    await state.clear()
    await message.answer("Маршрут удален." if deleted else "Удаление не выполнено.", reply_markup=admin_menu_keyboard())
