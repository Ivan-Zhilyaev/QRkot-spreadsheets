"""Эндпоинты для целевых проектов."""

from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.validators import (
    check_full_amount_not_less_invested,
    check_name_duplicate,
    check_project_can_be_deleted,
    check_project_exists,
    check_project_is_open,
)
from app.core.db import get_async_session
from app.core.user import current_superuser
from app.crud.charity_project import charity_project_crud
from app.models.donation import Donation
from app.schemas.charity_project import (
    CharityProjectCreate,
    CharityProjectDB,
    CharityProjectUpdate,
)
from app.services.investment import invest

router = APIRouter()
SessionDep = Annotated[AsyncSession, Depends(get_async_session)]


@router.get(
    '/',
    response_model=list[CharityProjectDB],
    response_model_exclude_none=True,
    summary='Получить все целевые проекты',
    description='Показать список всех целевых проектов.',
)
async def get_all_charity_projects(
    session: SessionDep,
):
    """Вернуть список всех целевых проектов."""
    return await charity_project_crud.get_multi(session)


@router.post(
    '/',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    summary='Создать целевой проект',
    description='Создать целевой проект.',
    dependencies=[Depends(current_superuser)],
)
async def create_charity_project(
    project: CharityProjectCreate,
    session: SessionDep,
):
    """Создать проект и распределить свободные пожертвования."""
    await check_name_duplicate(project.name, session)
    new_project = await charity_project_crud.create(
        project, session, commit=False
    )
    sources = (
        await session.execute(
            select(Donation)
            .where(Donation.fully_invested.is_(False))
            .order_by(Donation.create_date)
        )
    ).scalars().all()
    changed = invest(new_project, sources)
    session.add_all(changed)
    session.add(new_project)
    await session.commit()
    await session.refresh(new_project)
    return new_project


@router.patch(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    summary='Редактировать целевой проект',
    description=(
        'Редактировать целевой проект.\n\n'
        'Закрытый проект нельзя редактировать; '
        'нельзя установить требуемую сумму меньше уже вложенной.'
    ),
    dependencies=[Depends(current_superuser)],
)
async def update_charity_project(
    project_id: int,
    obj_in: CharityProjectUpdate,
    session: SessionDep,
):
    """Обновить проект с проверками бизнес-правил."""
    project = await check_project_exists(project_id, session)
    check_project_is_open(project)
    if obj_in.name is not None:
        await check_name_duplicate(obj_in.name, session)
    check_full_amount_not_less_invested(project, obj_in)
    project = await charity_project_crud.update(project, obj_in, session)
    if (
        project.full_amount == project.invested_amount
        and not project.fully_invested
    ):
        project.fully_invested = True
        project.close_date = datetime.now()
        session.add(project)
        await session.commit()
        await session.refresh(project)
    return project


@router.delete(
    '/{project_id}',
    response_model=CharityProjectDB,
    response_model_exclude_none=True,
    summary='Удалить целевой проект',
    description=(
        'Удалить целевой проект.\n\n'
        'Нельзя удалить проект, в который уже были инвестированы средства.'
    ),
    dependencies=[Depends(current_superuser)],
)
async def delete_charity_project(
    project_id: int,
    session: SessionDep,
):
    """Удалить проект, если в него не вложены средства."""
    project = await check_project_exists(project_id, session)
    check_project_can_be_deleted(project)
    return await charity_project_crud.remove(project, session)
