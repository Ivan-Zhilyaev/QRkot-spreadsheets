"""Константы проекта."""

NAME_MIN_LENGTH = 5
NAME_MAX_LENGTH = 100
DESCRIPTION_MIN_LENGTH = 10
PASSWORD_MIN_LENGTH = 3

# Константы для расчета времени
SECONDS_IN_MINUTE = 60
MINUTES_IN_HOUR = 60
HOURS_IN_DAY = 24
HOURS = 1
MINUTES_IN_DAY = HOURS_IN_DAY * MINUTES_IN_HOUR
JWT_LIFETIME_SECONDS = HOURS * MINUTES_IN_HOUR * SECONDS_IN_MINUTE

# Константы для Яндекс Диска
DEFAULT_REPORT_FOLDER = "Reports"
HTTP_TIMEOUT = 30.0

# Форматы Excel
TITLE_FORMAT = {'bold': True, 'font_size': 14}
HEADER_FORMAT = {
    'bold': True,
    'bg_color': '#2F75B5',
    'font_color': 'white',
    'border': 1,
    'align': 'center'
}
CELL_FORMAT = {'border': 1, 'align': 'center'}
TOTAL_FORMAT = {'bold': True, 'border': 1, 'align': 'left'}
