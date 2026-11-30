"""Точка входа приложения QRKot."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routers import main_router
from app.core.config import settings
from app.core.init_db import create_first_superuser


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Создать первого суперпользователя при старте."""
    await create_first_superuser()
    yield


app = FastAPI(
    title=settings.app_title,
    description='Сервис для поддержки котиков',
    version='0.1.0',
    lifespan=lifespan,
)

app.include_router(main_router)
