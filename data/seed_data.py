from pathlib import Path

from sqlalchemy import select

from database.crud import add_attraction, add_history_item, add_hotel, add_route, add_transport_info
from database.db import AsyncSessionLocal
from database.models import Attraction, HistoryCulture, Hotel, Route, TransportInfo

PLACEHOLDER_IMAGE = str(Path("assets/images/attraction-placeholder.png"))


ATTRACTIONS = [
    {
        "name": "Музей Савицкого в Нукусе",
        "description": "Один из самых известных музеев Центральной Азии с уникальной коллекцией авангарда и каракалпакского искусства.",
        "location": "Нукус",
        "latitude": 42.4736,
        "longitude": 59.6103,
        "website": "https://savitskymuseum.uz",
        "image_path": PLACEHOLDER_IMAGE,
    },
    {
        "name": "Аральское море",
        "description": "Знаковая природная и экологическая локация, интересная для экспедиций, фото-туров и изучения истории региона.",
        "location": "Север Каракалпакстана",
        "latitude": 45.0000,
        "longitude": 58.0000,
        "image_path": PLACEHOLDER_IMAGE,
    },
    {
        "name": "Кладбище кораблей в Муйнаке",
        "description": "Символ экологической истории региона и одна из самых известных точек для путешественников и фотографов.",
        "location": "Муйнак",
        "latitude": 43.7683,
        "longitude": 59.0214,
        "image_path": PLACEHOLDER_IMAGE,
    },
    {
        "name": "Крепость Аяз-Кала",
        "description": "Древний археологический комплекс в пустынной зоне Элликкалинского района, популярный среди любителей истории.",
        "location": "Элликкалинский район",
        "latitude": 42.0388,
        "longitude": 61.0269,
        "image_path": PLACEHOLDER_IMAGE,
    },
    {
        "name": "Топрак-Кала",
        "description": "Древняя столица Хорезма с впечатляющими остатками дворцовой и городской архитектуры.",
        "location": "Элликкалинский район",
        "latitude": 41.9289,
        "longitude": 60.8404,
        "image_path": PLACEHOLDER_IMAGE,
    },
    {
        "name": "Джампык-Кала",
        "description": "Археологический памятник на возвышенности с панорамными видами и историческим значением.",
        "location": "Караузякский район",
        "latitude": 42.6016,
        "longitude": 60.7643,
        "image_path": PLACEHOLDER_IMAGE,
    },
    {
        "name": "Миздахкан",
        "description": "Историко-мемориальный комплекс и древний некрополь рядом с Ходжейли, связанный с легендами и религиозной историей.",
        "location": "Ходжейли",
        "latitude": 42.4162,
        "longitude": 59.4617,
        "image_path": PLACEHOLDER_IMAGE,
    },
    {
        "name": "Устюртское плато",
        "description": "Природный регион с эффектными каньонами, степными пейзажами и возможностями для экспедиционного туризма.",
        "location": "Запад Каракалпакстана",
        "latitude": 44.0000,
        "longitude": 56.0000,
        "image_path": PLACEHOLDER_IMAGE,
    },
]

ROUTES = [
    {
        "name": "Историческое кольцо Хорезма",
        "description": "Маршрут по древним крепостям Аяз-Кала, Топрак-Кала и Джампык-Кала с выездом из Нукуса.",
        "start_point": "Нукус",
        "duration": "1 день",
        "map_url": "https://www.google.com/maps/search/Ayaz+Kala",
    },
    {
        "name": "Аральская экспедиция",
        "description": "Поездка в Муйнак, посещение кладбища кораблей и обзорной точки в направлении Аральского моря.",
        "start_point": "Нукус",
        "duration": "1-2 дня",
        "map_url": "https://www.google.com/maps/search/Muynak",
    },
    {
        "name": "Культурный Нукус",
        "description": "Городской маршрут по музею Савицкого, центральным улицам, рынкам и локальной кухне.",
        "start_point": "Нукус",
        "duration": "1 день",
        "map_url": "https://www.google.com/maps/search/Nukus",
    },
]

HOTELS = [
    {
        "name": "Jipek Joli Hotel",
        "description": "Популярный вариант проживания в Нукусе для туристов и деловых гостей.",
        "address": "Нукус, ул. А. Досназарова",
        "phone": "+998 61 222 22 22",
        "website": "https://jipekjoli.example.com",
    },
    {
        "name": "Ratmina Hotel",
        "description": "Уютная гостиница в Нукусе с удобным доступом к основным городским объектам.",
        "address": "Нукус, центральный район",
        "phone": "+998 61 223 33 33",
        "website": "https://ratmina.example.com",
    },
]

TRANSPORT_ITEMS = [
    {
        "title": "Как добраться до Нукуса",
        "description": "До Нукуса можно добраться самолетом, поездом и междугородними автобусами из Ташкента и соседних регионов.",
    },
    {
        "title": "Поездки в Муйнак",
        "description": "Для поездки в Муйнак часто используют такси, трансферы или организованные туры из Нукуса.",
    },
    {
        "title": "Локальный транспорт",
        "description": "Внутри городов доступны такси, маршрутки и частные трансферы. Для удаленных объектов удобнее арендовать авто с водителем.",
    },
]

HISTORY_ITEMS = [
    {
        "title": "Каракалпакская культура",
        "content": "Каракалпакстан известен богатым фольклором, ремеслами, национальной кухней, юртовыми традициями и музыкальным наследием.",
    },
    {
        "title": "Древние крепости",
        "content": "Крепости древнего Хорезма отражают многовековую историю региона и остаются ключевыми точками культурного туризма.",
    },
]


async def _table_has_rows(model: type[Attraction | Route | Hotel | TransportInfo | HistoryCulture]) -> bool:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(model).limit(1))
        return result.scalar_one_or_none() is not None


async def _sync_attraction_images() -> None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Attraction))
        attractions = result.scalars().all()
        placeholder_names = {item["name"] for item in ATTRACTIONS}
        changed = False
        for attraction in attractions:
            if attraction.name in placeholder_names and not attraction.image_path:
                attraction.image_path = PLACEHOLDER_IMAGE
                changed = True
        if changed:
            await session.commit()


async def seed_database() -> None:
    if not await _table_has_rows(Attraction):
        for item in ATTRACTIONS:
            await add_attraction(**item)

    if not await _table_has_rows(Route):
        for item in ROUTES:
            await add_route(**item)

    if not await _table_has_rows(Hotel):
        for item in HOTELS:
            await add_hotel(**item)

    if not await _table_has_rows(TransportInfo):
        for item in TRANSPORT_ITEMS:
            await add_transport_info(**item)

    if not await _table_has_rows(HistoryCulture):
        for item in HISTORY_ITEMS:
            await add_history_item(**item)

    await _sync_attraction_images()
