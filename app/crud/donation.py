"""CRUD-операции с пожертвованиями."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.donation import Donation
from app.models.user import User


class CRUDDonation(CRUDBase):
    """CRUD для модели Donation."""

    async def get_multi(self, session: AsyncSession):
        """Получить все пожертвования в порядке создания."""
        return await super().get_multi(
            session, order_by=Donation.create_date
        )

    async def get_by_user(
        self,
        session: AsyncSession,
        user: User,
    ):
        """Получить пожертвования пользователя в порядке создания."""
        result = await session.execute(
            select(Donation)
            .where(Donation.user_id == user.id)
            .order_by(Donation.create_date)
        )
        return result.scalars().all()


donation_crud = CRUDDonation(Donation)
