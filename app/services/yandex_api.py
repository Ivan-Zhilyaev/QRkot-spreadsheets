import io
from datetime import datetime, timedelta
from typing import Any, Dict, List

import xlsxwriter

from app.core.config import settings
from app.core.constants import (
    CELL_FORMAT,
    HEADER_FORMAT,
    MINUTES_IN_DAY,
    MINUTES_IN_HOUR,
    TITLE_FORMAT,
    TOTAL_FORMAT,
)
from app.core.yandex_client import YandexDiskClient


def format_time_delta(delta: timedelta) -> str:
    """Форматирует timedelta в строку вида 'X дн. Y ч.' или 'Y ч. Z мин.'."""
    total_minutes = int(delta.total_seconds() // MINUTES_IN_HOUR)
    days, rem_minutes = divmod(total_minutes, MINUTES_IN_DAY)
    hours, minutes = divmod(rem_minutes, MINUTES_IN_HOUR)

    if days:
        return f"{days} дн. {hours} ч."
    return f"{hours} ч. {minutes} мин."


async def create_simple_report(
    projects: List[Dict[str, Any]],
    yandex_client: YandexDiskClient
) -> str:
    """
    Создаёт Excel-отчёт по закрытым проектам и загружает его на Яндекс Диск.
    Возвращает публичную ссылку на файл.
    """
    now_date_time = datetime.now().strftime(settings.report_format)

    safe_filename = (
        f"QRKot_report_{now_date_time}"
        .replace(':', '-')
        .replace(' ', '_')
        .replace('/', '-')
    )

    upload_url, file_path = await yandex_client.create_excel_file(
        safe_filename
    )

    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet("Отчет")

    title_format = workbook.add_format(TITLE_FORMAT)
    header_format = workbook.add_format(HEADER_FORMAT)
    cell_format = workbook.add_format(CELL_FORMAT)
    total_format = workbook.add_format(TOTAL_FORMAT)

    worksheet.merge_range('A1:C1', f"Отчёт от {now_date_time}", title_format)

    headers = ['Название проекта', 'Время сбора', 'Описание']
    for col, header in enumerate(headers):
        worksheet.write(1, col, header, header_format)

    for row, project in enumerate(projects, start=2):
        worksheet.write(row, 0, str(project['name']), cell_format)
        time_str = format_time_delta(project['time_delta'])
        worksheet.write(row, 1, time_str, cell_format)
        worksheet.write(row, 2, str(project['description']), cell_format)

    total_row = 2 + len(projects)
    worksheet.merge_range(
        total_row, 0, total_row, 2,
        f"Всего проектов: {len(projects)}",
        total_format
    )

    worksheet.set_column('A:A', 25)
    worksheet.set_column('B:B', 20)
    worksheet.set_column('C:C', 40)

    workbook.close()
    output.seek(0)

    await yandex_client.upload_file(upload_url, output.getvalue())

    public_url = await yandex_client.publish_file(file_path)
    return public_url
