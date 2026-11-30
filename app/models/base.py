"""Абстрактная модель с общими полями проекта и пожертвования."""

from datetime import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, CommonMixin


class AbstractDonationProject(CommonMixin, Base):
    """Общие поля для CharityProject и Donation."""

    __abstract__ = True
    __table_args__ = (
        CheckConstraint(
            'full_amount > 0',
            name='ck_full_amount_positive',
        ),
        CheckConstraint(
            'invested_amount >= 0',
            name='ck_invested_amount_non_negative',
        ),
        CheckConstraint(
            'invested_amount <= full_amount',
            name='ck_invested_not_exceed_full',
        ),
    )

    full_amount: Mapped[int] = mapped_column(Integer, nullable=False)
    invested_amount: Mapped[int] = mapped_column(
        Integer, default=0, nullable=False
    )
    fully_invested: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    create_date: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, nullable=False
    )
    close_date: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )

    def __repr__(self) -> str:
        """Отладочное представление объекта."""
        return (
            f'{self.__class__.__name__}(id={self.id}, '
            f'full_amount={self.full_amount}, '
            f'invested_amount={self.invested_amount}, '
            f'fully_invested={self.fully_invested})'
        )
