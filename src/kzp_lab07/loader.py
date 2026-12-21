"""Завантаження та валідація CSV-даних безпосередньо в об'єкти бронювань."""

import csv
import math
from datetime import date
from pathlib import Path

from kzp_lab07.errors import DataError
from kzp_lab07.models import Booking, PremiumBooking, StandardBooking

REQUIRED_COLUMNS = ("room", "guest", "check_in", "check_out", "rate")
PREMIUM_RATE_THRESHOLD = 2000.0


def _parse_required_cell(row: dict[str, str | None], column: str, row_number: int) -> str:
    """Повертає очищене значення обов'язкового поля або піднімає DataError."""
    raw_value = row.get(column)
    if raw_value is None:
        raise DataError(f"Рядок {row_number}: відсутнє значення поля '{column}'")
    cleaned = raw_value.strip()
    if not cleaned:
        raise DataError(f"Рядок {row_number}: порожнє значення поля '{column}'")
    return cleaned


def _parse_date(raw_value: str, field_name: str, row_number: int) -> date:
    """Перетворює рядок ISO YYYY-MM-DD на date."""
    try:
        return date.fromisoformat(raw_value)
    except ValueError as error:
        raise DataError(
            f"Рядок {row_number}: дата {field_name} має бути у форматі YYYY-MM-DD"
        ) from error


def build_booking(row: dict[str, str | None], row_number: int) -> Booking:
    """Перетворює один рядок CSV на екземпляр StandardBooking або PremiumBooking."""
    if None in row:
        raise DataError(f"Рядок {row_number}: містить зайві стовпці")

    raw_room = _parse_required_cell(row, "room", row_number)
    guest = _parse_required_cell(row, "guest", row_number)
    raw_check_in = _parse_required_cell(row, "check_in", row_number)
    raw_check_out = _parse_required_cell(row, "check_out", row_number)
    raw_rate = _parse_required_cell(row, "rate", row_number)

    try:
        room = int(raw_room)
    except ValueError as error:
        raise DataError(
            f"Рядок {row_number}: поле 'room' має бути цілим числом ({raw_room!r})"
        ) from error

    try:
        rate = float(raw_rate)
    except ValueError as error:
        raise DataError(
            f"Рядок {row_number}: поле 'rate' має бути числом ({raw_rate!r})"
        ) from error

    if not math.isfinite(rate):
        raise DataError(f"Рядок {row_number}: поле 'rate' має бути скінченним числом")

    check_in = _parse_date(raw_check_in, "check_in", row_number)
    check_out = _parse_date(raw_check_out, "check_out", row_number)

    raw_type = row.get("booking_type")
    booking_type = raw_type.strip().lower() if raw_type is not None else ""

    try:
        if booking_type == "standard":
            return StandardBooking(room, guest, check_in, check_out, rate)
        if booking_type == "premium":
            return PremiumBooking(room, guest, check_in, check_out, rate)
        if booking_type:
            raise DataError(
                f"Рядок {row_number}: значення 'booking_type' має бути standard або premium"
            )
        if rate >= PREMIUM_RATE_THRESHOLD:
            return PremiumBooking(room, guest, check_in, check_out, rate)
        return StandardBooking(room, guest, check_in, check_out, rate)
    except (ValueError, TypeError) as error:
        if isinstance(error, DataError):
            raise
        raise DataError(f"Рядок {row_number}: {error}") from error


def load_bookings(path: str | Path) -> list[Booking]:
    """Зчитує CSV у кодуванні UTF-8 та повертає список типізованих об'єктів Booking."""
    csv_path = Path(path)
    try:
        with csv_path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None:
                raise DataError("CSV-файл порожній: відсутній рядок заголовка")

            header = [name.strip() for name in reader.fieldnames]
            missing = [column for column in REQUIRED_COLUMNS if column not in header]
            if missing:
                missing_text = ", ".join(missing)
                raise DataError(f"Некоректний заголовок CSV: відсутні стовпці {missing_text}")

            reader.fieldnames = header
            return [
                build_booking(row, row_number) for row_number, row in enumerate(reader, start=2)
            ]
    except DataError:
        raise
    except (OSError, UnicodeDecodeError) as error:
        raise DataError(f"Не вдалося відкрити або прочитати файл {csv_path}: {error}") from error
