from collections.abc import Sequence

from sqlalchemy import desc, func, select

from database.db import AsyncSessionLocal
from database.models import Attraction, HistoryCulture, Hotel, QueryHistory, Route, TransportInfo, User


async def get_or_create_user(
    telegram_id: int,
    username: str | None,
    first_name: str | None,
    last_name: str | None,
    language_code: str | None,
) -> User:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if user:
            return user

        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            language_code=language_code,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return user


async def set_ai_mode(telegram_id: int, enabled: bool) -> None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if not user:
            return
        user.ai_mode_enabled = enabled
        await session.commit()


async def is_ai_mode_enabled(telegram_id: int) -> bool:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User.ai_mode_enabled).where(User.telegram_id == telegram_id))
        enabled = result.scalar_one_or_none()
        return bool(enabled)


async def create_query_history(telegram_id: int, question: str, answer: str, source: str) -> None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalar_one_or_none()
        if not user:
            return
        query = QueryHistory(user_id=user.id, question=question, answer=answer, source=source)
        session.add(query)
        await session.commit()


async def get_users_count() -> int:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(func.count(User.id)))
        return int(result.scalar_one())


async def get_popular_questions(limit: int = 10) -> list[tuple[str, int]]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(QueryHistory.question, func.count(QueryHistory.question).label("total"))
            .group_by(QueryHistory.question)
            .order_by(desc("total"))
            .limit(limit)
        )
        return [(row[0], row[1]) for row in result.all()]


async def add_attraction(
    name: str,
    description: str,
    location: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
    image_path: str | None = None,
    website: str | None = None,
) -> Attraction:
    async with AsyncSessionLocal() as session:
        item = Attraction(
            name=name,
            description=description,
            location=location,
            latitude=latitude,
            longitude=longitude,
            image_path=image_path,
            website=website,
        )
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item


async def add_route(
    name: str,
    description: str,
    start_point: str | None = None,
    duration: str | None = None,
    map_url: str | None = None,
) -> Route:
    async with AsyncSessionLocal() as session:
        item = Route(
            name=name,
            description=description,
            start_point=start_point,
            duration=duration,
            map_url=map_url,
        )
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item


async def add_hotel(
    name: str,
    description: str,
    address: str | None = None,
    phone: str | None = None,
    website: str | None = None,
) -> Hotel:
    async with AsyncSessionLocal() as session:
        item = Hotel(
            name=name,
            description=description,
            address=address,
            phone=phone,
            website=website,
        )
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item


async def add_transport_info(title: str, description: str) -> TransportInfo:
    async with AsyncSessionLocal() as session:
        item = TransportInfo(title=title, description=description)
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item


async def add_history_item(title: str, content: str) -> HistoryCulture:
    async with AsyncSessionLocal() as session:
        item = HistoryCulture(title=title, content=content)
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item


async def update_attraction(item_id: int, **kwargs: object) -> Attraction | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Attraction).where(Attraction.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            return None
        for key, value in kwargs.items():
            setattr(item, key, value)
        await session.commit()
        await session.refresh(item)
        return item


async def delete_attraction(item_id: int) -> bool:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Attraction).where(Attraction.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            return False
        await session.delete(item)
        await session.commit()
        return True


async def update_route(item_id: int, **kwargs: object) -> Route | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Route).where(Route.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            return None
        for key, value in kwargs.items():
            setattr(item, key, value)
        await session.commit()
        await session.refresh(item)
        return item


async def delete_route(item_id: int) -> bool:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Route).where(Route.id == item_id))
        item = result.scalar_one_or_none()
        if not item:
            return False
        await session.delete(item)
        await session.commit()
        return True


async def get_all_attractions() -> Sequence[Attraction]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Attraction).order_by(Attraction.name))
        return result.scalars().all()


async def get_attraction_by_id(item_id: int) -> Attraction | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Attraction).where(Attraction.id == item_id))
        return result.scalar_one_or_none()


async def get_all_routes() -> Sequence[Route]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Route).order_by(Route.name))
        return result.scalars().all()


async def get_route_by_id(item_id: int) -> Route | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Route).where(Route.id == item_id))
        return result.scalar_one_or_none()


async def get_all_hotels() -> Sequence[Hotel]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Hotel).order_by(Hotel.name))
        return result.scalars().all()


async def get_hotel_by_id(item_id: int) -> Hotel | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Hotel).where(Hotel.id == item_id))
        return result.scalar_one_or_none()


async def get_all_transport_items() -> Sequence[TransportInfo]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(TransportInfo).order_by(TransportInfo.title))
        return result.scalars().all()


async def get_transport_item_by_id(item_id: int) -> TransportInfo | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(TransportInfo).where(TransportInfo.id == item_id))
        return result.scalar_one_or_none()


async def get_all_history_items() -> Sequence[HistoryCulture]:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(HistoryCulture).order_by(HistoryCulture.title))
        return result.scalars().all()


async def get_history_item_by_id(item_id: int) -> HistoryCulture | None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(HistoryCulture).where(HistoryCulture.id == item_id))
        return result.scalar_one_or_none()
