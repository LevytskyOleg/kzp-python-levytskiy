"""Модуль форматування та запису текстового звіту у кодуванні UTF-8."""

from __future__ import annotations

from pathlib import Path


def format_report(summary: dict[str, object]) -> str:
    """Формує детермінований текстовий звіт за результатами аналізу бронювань."""
    guests = sorted(str(guest) for guest in summary["unique_guests"])  # type: ignore[attr-defined]
    by_rate: dict[float, int] = summary["bookings_by_rate"]  # type: ignore[assignment]
    occupied_rooms: list[int] = summary["occupied_rooms"]  # type: ignore[assignment]

    lines = [
        f"Контрольна дата: {summary['reference_date']}",
        f"Усього записів у файлі: {summary['total_records']}",
        f"Активних бронювань (завантаження): {summary['active_count']}",
        f"Зайнятих унікальних номерів: {summary['occupied_rooms_count']} ({occupied_rooms})",
        f"Найдовше проживання (ночей): {summary['longest_stay_nights']}",
        f"Унікальні гості ({len(guests)}): {', '.join(guests) if guests else 'немає'}",
        "Кількість бронювань за тарифом:",
    ]

    if by_rate:
        for rate, count in sorted(by_rate.items()):
            lines.append(f"  {rate:.2f}: {count}")
    else:
        lines.append("  немає активних бронювань")

    reserved_keys = {
        "reference_date",
        "total_records",
        "active_count",
        "occupied_rooms_count",
        "occupied_rooms",
        "longest_stay_nights",
        "unique_guests",
        "bookings_by_rate",
    }
    extra_keys = sorted(key for key in summary if key not in reserved_keys)
    for key in extra_keys:
        value = summary[key]
        if isinstance(value, float):
            lines.append(f"{key}: {value:.2f}")
        else:
            lines.append(f"{key}: {value}")

    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює батьківські каталоги за потреби та записує звіт у UTF-8 через with."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
