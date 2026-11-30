"""Подключение к базе данных и сессии."""

from sqlalchemy import Integer
from sqlalchemy.ext.asyncio import (
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    declared_attr,
    mapped_column,
)

from app.core.config import settings


class Base(DeclarativeBase):
    """Базовый класс моделей."""


class CommonMixin:
    """Миксин с id и именем таблицы."""

    @declared_attr
    def __tablename__(cls) -> str:
        """Имя таблицы по имени класса в нижнем регистре."""
        return cls.__name__.lower()

    id: Mapped[int] = mapped_column(Integer, primary_key=True)


engine = create_async_engine(settings.database_url)
AsyncSessionLocal = async_sessionmaker(
    engine, expire_on_commit=False
)


async def get_async_session():
    """Генератор асинхронных сессий для DI."""
    async with AsyncSessionLocal() as session:
        yield session
