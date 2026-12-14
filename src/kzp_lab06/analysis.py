"""Модуль аналізу даних бронювань готелю для Варіанту 14."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date

DEFAULT_REFERENCE_DATE = date(2026, 6, 10)
ALLOWED_METRICS = {"nights", "rate", "total_cost"}


def stay_nights(record: dict[str, object]) -> int:
    """Обчислює тривалість проживання в ночах для одного запису."""
    check_in = record["check_in"]
    check_out = record["check_out"]
    if not isinstance(check_in, date) or not isinstance(check_out, date):
        raise ValueError("Поля check_in та check_out мають бути типу date")
    return (check_out - check_in).days


def active_bookings(
    records: Iterable[dict[str, object]],
    reference_date: date = DEFAULT_REFERENCE_DATE,
) -> list[dict[str, object]]:
    """Відбирає бронювання, активні на задану дату (check_in <= reference_date < check_out)."""
    return [
        record
        for record in records
        if isinstance(record["check_in"], date)
        and isinstance(record["check_out"], date)
        and record["check_in"] <= reference_date < record["check_out"]
    ]


def unique_guests(records: Iterable[dict[str, object]]) -> set[str]:
    """Повертає множину унікальних гостей."""
    return {str(record["guest"]) for record in records}


def bookings_by_rate(records: list[dict[str, object]]) -> dict[float, int]:
    """Підраховує кількість бронювань за кожним тарифом у відсортованому порядку ключів."""
    rates = {float(record["rate"]) for record in records}
    return {
        rate: sum(1 for record in records if float(record["rate"]) == rate)
        for rate in sorted(rates)
    }


def summarize(
    records: list[dict[str, object]],
    *metrics: str,
    reference_date: date = DEFAULT_REFERENCE_DATE,
    **labels: str,
) -> dict[str, object]:
    """Формує підсумкову статистику активних бронювань на reference_date та довільні метрики.

    Args:
        records: повний список записів бронювань.
        *metrics: назви числових метрик для підсумовування (``nights``, ``rate``, ``total_cost``).
        reference_date: контрольна дата для відбору активних бронювань.
        **labels: користувацькі підписи для вибраних метрик.

    Returns:
        Словник із показниками завантаження номерів, найдовшого проживання, множиною гостей,
        розподілом за тарифами та обчисленими додатковими метриками.

    Raises:
        ValueError: якщо передано невідому назву метрики.
    """
    for metric in metrics:
        if metric not in ALLOWED_METRICS:
            raise ValueError(f"Невідома метрика: {metric}")

    selected = active_bookings(records, reference_date=reference_date)
    occupied_rooms = {int(record["room"]) for record in selected}
    nights_list = [stay_nights(record) for record in selected]

    result: dict[str, object] = {
        "reference_date": reference_date.isoformat(),
        "total_records": len(records),
        "active_count": len(selected),
        "occupied_rooms_count": len(occupied_rooms),
        "occupied_rooms": sorted(occupied_rooms),
        "longest_stay_nights": max(nights_list) if nights_list else 0,
        "unique_guests": unique_guests(selected),
        "bookings_by_rate": bookings_by_rate(selected),
    }

    for metric in metrics:
        key = labels.get(metric, metric)
        if metric == "nights":
            total_value = float(sum(nights_list))
        elif metric == "rate":
            total_value = sum(float(record["rate"]) for record in selected)
        else:
            total_value = sum(float(record["rate"]) * stay_nights(record) for record in selected)
        result[key] = total_value

    return result
