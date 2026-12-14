"""Інтерфейс командного рядка (CLI) для обробки бронювань готелю."""

from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from kzp_lab06.analysis import DEFAULT_REFERENCE_DATE, summarize
from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records
from kzp_lab06.reporting import format_report, write_report


def _print_error(message: str) -> None:
    """Виводить повідомлення про помилку в stderr у кодуванні UTF-8."""
    try:
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    print(f"Помилка даних: {message}", file=sys.stderr)


def _parse_reference_date(raw_date: str) -> date:
    """Перетворює рядок ISO-дати YYYY-MM-DD у date або піднімає DataError."""
    try:
        return date.fromisoformat(raw_date)
    except ValueError as error:
        raise DataError(
            f"Некоректний формат reference-date '{raw_date}': очікується YYYY-MM-DD"
        ) from error


def main(argv: list[str] | None = None) -> int:
    """Розбирає аргументи CLI, завантажує CSV, формує та записує звіт."""
    parser = argparse.ArgumentParser(
        prog="kzp-lab06",
        description="Аналіз CSV-даних бронювань готелю (Варіант 14).",
    )
    parser.add_argument("input_csv", type=Path, help="Шлях до вхідного CSV-файлу")
    parser.add_argument("output_report", type=Path, help="Шлях до вихідного текстового звіту")
    parser.add_argument(
        "--reference-date",
        default=DEFAULT_REFERENCE_DATE.isoformat(),
        help="Контрольна дата у форматі YYYY-MM-DD (за замовчуванням 2026-06-10)",
    )
    args = parser.parse_args(argv)

    try:
        ref_date = _parse_reference_date(args.reference_date)
        records = load_records(args.input_csv)
        summary = summarize(
            records,
            "nights",
            "total_cost",
            reference_date=ref_date,
            nights="Загальна кількість ночей (активні)",
            total_cost="Загальна вартість проживання (активні)",
        )
        write_report(args.output_report, format_report(summary))
    except DataError as error:
        _print_error(str(error))
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
