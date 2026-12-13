from datetime import date, datetime, time, timedelta
from decimal import Decimal, InvalidOperation


class DomainError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def text(data, key, label, max_length=180, required=True):
    value = data.get(key, '')
    if not isinstance(value, str):
        raise DomainError(f'{label}: очікується текст.')
    value = value.strip()
    if required and not value:
        raise DomainError(f'{label}: обов’язкове поле.')
    if len(value) > max_length:
        raise DomainError(f'{label}: максимум {max_length} символів.')
    return value


def integer(data, key, label, minimum=0, default=None):
    value = data.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise DomainError(f'{label}: очікується ціле число.')
    try:
        value = int(value)
    except (ValueError, TypeError):
        raise DomainError(f'{label}: очікується ціле число.') from None
    if value < minimum or value > 2147483647:
        raise DomainError(f'{label}: неприпустиме значення.')
    return value


def money(data, key='price'):
    try:
        value = Decimal(str(data.get(key)))
        if not value.is_finite() or value < 0 or value > Decimal('999999999999.99') or value != value.quantize(Decimal('0.01')):
            raise ValueError
        return value.quantize(Decimal('0.01'))
    except (InvalidOperation, ValueError, TypeError):
        raise DomainError('Ціна має бути невід’ємним числом з максимум двома знаками після коми.') from None


def choice(data, key, allowed, label):
    value = data.get(key)
    if not isinstance(value, str) or value not in allowed:
        raise DomainError(f'{label}: невідоме значення.')
    return value


def boolean(data, key, default=True):
    value = data.get(key, default)
    if not isinstance(value, bool):
        raise DomainError(f'{key}: очікується логічне значення.')
    return value


def parse_date(value, label='Дата'):
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        raise DomainError(f'{label}: формат YYYY-MM-DD.') from None


def day_bounds(value):
    try:
        start = datetime.combine(value, time.min)
        return start, start + timedelta(days=1)
    except OverflowError:
        raise DomainError('Дата поза допустимим діапазоном.') from None
