"""Консольний інтерфейс (CLI) для об'єктної обробки бронювань готелю."""

import argparse
import sys
from collections.abc import Sequence
from datetime import date

from kzp_lab07.analysis import DEFAULT_REFERENCE_DATE, summarize_bookings
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_bookings
from kzp_lab07.reporting import format_report, write_report


def build_parser() -> argparse.ArgumentParser:
    """Створює парсер аргументів командного рядка."""
    parser = argparse.ArgumentParser(
        description="Аналіз CSV-даних бронювань готелю з використанням ООП-моделі (ЛР № 7)."
    )
    parser.add_argument("input_csv", help="Шлях до вхідного CSV-файлу у кодуванні UTF-8.")
    parser.add_argument("output_report", help="Шлях до вихідного текстового звіту.")
    parser.add_argument(
        "--reference-date",
        default=DEFAULT_REFERENCE_DATE.isoformat(),
        help="Контрольна дата у форматі YYYY-MM-DD (типово: 2026-06-10).",
    )
    return parser


def _parse_reference_date(raw_date: str) -> date:
    """Перетворює аргумент --reference-date на date або піднімає DataError."""
    try:
        return date.fromisoformat(raw_date)
    except ValueError as error:
        raise DataError(
            f"Некоректний формат контрольної дати ({raw_date!r}): очікується YYYY-MM-DD"
        ) from error


def main(argv: Sequence[str] | None = None) -> int:
    """Запускає обробку CSV та повертає 0 при успіху або 2 при очікуваній помилці."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        reference_date = _parse_reference_date(args.reference_date)
        bookings = load_bookings(args.input_csv)
        summary = summarize_bookings(bookings, reference_date=reference_date)
        report_text = format_report(summary)
        write_report(args.output_report, report_text)
    except DataError as error:
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8")
        print(f"Помилка даних: {error}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
