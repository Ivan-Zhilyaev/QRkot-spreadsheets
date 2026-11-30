"""Pydantic-схемы пожертвования."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, PositiveInt


class DonationCreate(BaseModel):
    """Схема создания пожертвования."""

    full_amount: PositiveInt
    comment: str | None = None

    model_config = ConfigDict(extra='forbid')


class DonationDB(BaseModel):
    """Схема ответа при создании пожертвования."""

    full_amount: int
    comment: str | None = None
    id: int
    create_date: datetime

    model_config = ConfigDict(from_attributes=True)


class DonationFullInfoDB(DonationDB):
    """Схема полной информации о пожертвовании."""

    invested_amount: int
    fully_invested: bool
    close_date: datetime | None = None
    user_id: int | None = None
