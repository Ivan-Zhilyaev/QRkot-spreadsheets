"""Модель пожертвования."""

from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import AbstractDonationProject


class Donation(AbstractDonationProject):
    """Пожертвование в фонд."""

    __tablename__ = 'donation'

    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    user_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey('user.id', name='fk_donation_user_id_user'),
        nullable=True,
    )
