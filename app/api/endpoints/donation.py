"""Эндпоинты для пожертвований."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser, current_user
from app.crud.donation import donation_crud
from app.models.charity_project import CharityProject
from app.models.user import User
from app.schemas.donation import (
    DonationCreate,
    DonationDB,
    DonationFullInfoDB,
)
from app.services.investment import invest

router = APIRouter()
SessionDep = Annotated[AsyncSession, Depends(get_async_session)]


@router.get(
    '/',
    response_model=list[DonationFullInfoDB],
    response_model_exclude_none=True,
    summary='Получить все пожертвования',
    description='Показать список всех пожертвований.',
    dependencies=[Depends(current_superuser)],
)
async def get_all_donations(
    session: SessionDep,
):
    """Вернуть все пожертвования в порядке создания. Только суперюзер."""
    return await donation_crud.get_multi(session)


@router.post(
    '/',
    response_model=DonationDB,
    response_model_exclude_none=True,
    summary='Создать пожертвование',
    description='Создать пожертвование.',
)
async def create_donation(
    donation: DonationCreate,
    session: SessionDep,
    user: Annotated[User, Depends(current_user)],
):
    """Создать пожертвование и распределить его по проектам."""
    new_donation = await donation_crud.create(
        donation, session, commit=False, user=user
    )
    sources = (
        await session.execute(
            select(CharityProject)
            .where(CharityProject.fully_invested.is_(False))
            .order_by(CharityProject.create_date)
        )
    ).scalars().all()
    changed = invest(new_donation, sources)
    session.add_all(changed)
    session.add(new_donation)
    await session.commit()
    await session.refresh(new_donation)
    return new_donation


@router.get(
    '/my',
    response_model=list[DonationDB],
    response_model_exclude_none=True,
    summary='Получить мои пожертвования',
    description='Показать список пожертвований текущего пользователя.',
)
async def get_my_donations(
    session: SessionDep,
    user: Annotated[User, Depends(current_user)],
):
    """Вернуть пожертвования текущего пользователя."""
    return await donation_crud.get_by_user(session=session, user=user)
