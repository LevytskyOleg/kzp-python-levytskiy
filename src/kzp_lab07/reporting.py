"""Форматування та детермінований запис підсумкового звіту у UTF-8."""

from pathlib import Path

from kzp_lab07.models import OccupancySummary


def format_report(summary: OccupancySummary, include_oop_total: bool = True) -> str:
    """Формує стабільний текстовий звіт, сумісний із форматом ЛР № 6."""
    rooms_text = f"[{', '.join(str(room) for room in summary.occupied_rooms)}]"
    guests_text = ", ".join(summary.unique_guests)

    lines = [
        f"Контрольна дата: {summary.reference_date.isoformat()}",
        f"Усього записів у файлі: {summary.total_records}",
        f"Активних бронювань (завантаження): {summary.active_count}",
        f"Зайнятих унікальних номерів: {len(summary.occupied_rooms)} ({rooms_text})",
        f"Найдовше проживання (ночей): {summary.longest_stay_nights}",
        f"Унікальні гості ({len(summary.unique_guests)}): {guests_text}",
        "Кількість бронювань за тарифом:",
    ]

    for rate, count in summary.bookings_by_rate:
        lines.append(f"  {rate:.2f}: {count}")

    lines.append(f"Загальна вартість проживання (активні): {summary.total_base_cost:.2f}")
    lines.append(f"Загальна кількість ночей (активні): {summary.total_nights:.2f}")

    if include_oop_total:
        lines.append(
            f"Загальна вартість із надбавками (OOP total_price): "
            f"{summary.total_price_with_surcharges:.2f}"
        )

    return "\n".join(lines) + "\n"


def write_report(path: str | Path, text: str) -> Path:
    """Створює батьківські каталоги за потреби та записує звіт у кодуванні UTF-8."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
    return output_path
