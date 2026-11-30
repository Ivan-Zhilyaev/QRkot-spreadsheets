"""CRUD-операции с целевыми проектами."""

from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models.charity_project import CharityProject


class CRUDCharityProject(CRUDBase):
    """CRUD для модели CharityProject."""

    async def get_project_id_by_name(
        self,
        project_name: str,
        session: AsyncSession,
    ) -> int | None:
        """Вернуть id проекта с указанным именем."""
        result = await session.execute(
            select(CharityProject.id).where(
                CharityProject.name == project_name
            )
        )
        return result.scalars().first()

    async def get_by_name(
        self,
        project_name: str,
        session: AsyncSession,
    ) -> CharityProject | None:
        """Вернуть проект с указанным именем."""
        result = await session.execute(
            select(CharityProject).where(
                CharityProject.name == project_name
            )
        )
        return result.scalars().first()

    async def get_projects_by_completion_rate(
        self, session: AsyncSession
    ) -> list[dict]:
        """
        Возвращает список закрытых проектов, отсортированных по времени сбора.
        Каждый проект представлен словарем с названием, описанием и time_delta.
        """

        stmt = select(CharityProject).where(
            CharityProject.fully_invested.is_(True)
        )
        result = await session.execute(stmt)
        projects = result.scalars().all()

        report_data = []
        for project in projects:
            if project.close_date and project.create_date:
                time_delta = project.close_date - project.create_date
            else:
                time_delta = timedelta(0)

            report_data.append({
                'name': project.name,
                'time_delta': time_delta,
                'description': project.description
            })

        report_data.sort(key=lambda x: x['time_delta'])

        return report_data


charity_project_crud = CRUDCharityProject(CharityProject)
