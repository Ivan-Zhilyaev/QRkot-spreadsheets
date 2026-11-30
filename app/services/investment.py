"""Логика инвестирования пожертвований в проекты."""

from datetime import datetime
from typing import Sequence

from app.models.base import AbstractDonationProject


def invest(
    target: AbstractDonationProject,
    sources: Sequence[AbstractDonationProject],
) -> list[AbstractDonationProject]:
    """Распределить свободные средства sources в target.

    target — только что созданный объект.
    sources — незавершённые объекты, извлечённые из БД.
    Возвращает список изменённых объектов из sources.
    """
    changed = []
    target_remaining = target.full_amount - target.invested_amount
    for source in sources:
        if target_remaining <= 0:
            break
        source_remaining = source.full_amount - source.invested_amount
        if source_remaining <= 0:
            continue
        transfer = min(target_remaining, source_remaining)
        target.invested_amount += transfer
        source.invested_amount += transfer
        target_remaining -= transfer
        if source.invested_amount >= source.full_amount:
            source.fully_invested = True
            source.close_date = datetime.now()
        changed.append(source)
    if target.invested_amount >= target.full_amount:
        target.fully_invested = True
        target.close_date = datetime.now()
    return changed
