"""Модель целевого проекта."""

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.constants import NAME_MAX_LENGTH
from app.models.base import AbstractDonationProject


class CharityProject(AbstractDonationProject):
    """Целевой проект фонда."""

    __tablename__ = 'charityproject'

    name: Mapped[str] = mapped_column(
        String(NAME_MAX_LENGTH), unique=True, nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
