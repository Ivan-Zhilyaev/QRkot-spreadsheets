"""Настройки FastAPI Users: менеджер, бэкенд, зависимости."""

from typing import Annotated

from fastapi import Depends
from fastapi_users import (
    BaseUserManager,
    FastAPIUsers,
    IntegerIDMixin,
    InvalidPasswordException,
)
from fastapi_users.authentication import (
    AuthenticationBackend,
    BearerTransport,
    JWTStrategy,
)
from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.constants import JWT_LIFETIME_SECONDS, PASSWORD_MIN_LENGTH
from app.core.db import get_async_session
from app.models.user import User
from app.schemas.user import UserCreate


async def get_user_db(
    session: Annotated[AsyncSession, Depends(get_async_session)],
):
    """Вернуть объект базы пользователей для FastAPI Users."""
    yield SQLAlchemyUserDatabase(session, User)


bearer_transport = BearerTransport(tokenUrl='auth/jwt/login')


def get_jwt_strategy() -> JWTStrategy:
    """Вернуть стратегию JWT с секретом и временем жизни."""
    return JWTStrategy(
        secret=settings.secret,
        lifetime_seconds=JWT_LIFETIME_SECONDS,
    )


auth_backend = AuthenticationBackend(
    name='jwt',
    transport=bearer_transport,
    get_strategy=get_jwt_strategy,
)


class UserManager(IntegerIDMixin, BaseUserManager[User, int]):
    """Менеджер пользователей с кастомной валидацией пароля."""

    async def validate_password(
        self,
        password: str,
        user: UserCreate | User,
    ) -> None:
        """Проверить пароль пользователя."""
        if len(password) < PASSWORD_MIN_LENGTH:
            raise InvalidPasswordException(
                reason=(
                    f'Пароль должен содержать не менее '
                    f'{PASSWORD_MIN_LENGTH} символов'
                )
            )
        if user.email in password:
            raise InvalidPasswordException(
                reason='Пароль не может содержать ваш email'
            )


async def get_user_manager(user_db=Depends(get_user_db)):
    """Вернуть объект менеджера пользователей."""
    yield UserManager(user_db)


fastapi_users = FastAPIUsers[User, int](
    get_user_manager,
    [auth_backend],
)

current_user = fastapi_users.current_user(active=True)
current_superuser = fastapi_users.current_user(
    active=True,
    superuser=True,
)
