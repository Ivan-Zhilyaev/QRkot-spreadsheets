"""Базовый CRUD-класс."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class CRUDBase:
    """Универсальные операции с моделью."""

    def __init__(self, model):
        """Сохранить модель, с которой работает CRUD."""
        self.model = model

    async def get(self, obj_id: int, session: AsyncSession):
        """Получить объект по id."""
        result = await session.execute(
            select(self.model).where(self.model.id == obj_id)
        )
        return result.scalars().first()

    async def get_multi(
        self,
        session: AsyncSession,
        order_by=None,
    ):
        """Получить все объекты, опционально с сортировкой."""
        statement = select(self.model)
        if order_by is not None:
            statement = statement.order_by(order_by)
        result = await session.execute(statement)
        return result.scalars().all()

    async def create(
        self,
        obj_in,
        session: AsyncSession,
        commit: bool = True,
        user: User | None = None,
    ):
        """Создать объект из Pydantic-схемы.

        При commit=False объект только добавляется в сессию и
        получает id через flush, без фиксации транзакции.
        """
        obj_in_data = obj_in.model_dump()
        if user is not None:
            obj_in_data['user_id'] = user.id
        db_obj = self.model(**obj_in_data)
        session.add(db_obj)
        if commit:
            await session.commit()
            await session.refresh(db_obj)
        else:
            await session.flush()
        return db_obj

    async def update(self, db_obj, obj_in, session: AsyncSession):
        """Обновить объект переданными полями."""
        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        session.add(db_obj)
        await session.commit()
        await session.refresh(db_obj)
        return db_obj

    async def remove(self, db_obj, session: AsyncSession):
        """Удалить объект."""
        await session.delete(db_obj)
        await session.commit()
        return db_obj
