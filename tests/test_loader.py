"""Тести завантаження та валідації CSV-даних бронювань готелю."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records


def test_load_records_valid_and_quoted_comma(tmp_path: Path) -> None:
    """Перевіряє коректне читання CSV, перетворення типів та екрановану кому в імені."""
    csv_file = tmp_path / "valid.csv"
    csv_file.write_text(
        "room,guest,check_in,check_out,rate\n"
        '101,"Коваленко, Олена",2026-06-08,2026-06-12,1500.50\n'
        "202,Іван Петренко,2026-06-10,2026-06-15,2400.00\n",
        encoding="utf-8",
    )

    records = load_records(csv_file)

    assert len(records) == 2
    assert records[0] == {
        "room": 101,
        "guest": "Коваленко, Олена",
        "check_in": date(2026, 6, 8),
        "check_out": date(2026, 6, 12),
        "rate": 1500.50,
    }


def test_load_records_empty_table_returns_empty_list(tmp_path: Path) -> None:
    """Перевіряє правило для порожнього CSV (тільки рядок заголовка)."""
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("room,guest,check_in,check_out,rate\n", encoding="utf-8")

    assert load_records(csv_file) == []


def test_load_records_missing_column_raises_data_error(tmp_path: Path) -> None:
    """Перевіряє виняток DataError у разі відсутності обов'язкового стовпця."""
    csv_file = tmp_path / "missing_col.csv"
    csv_file.write_text(
        "room,guest,check_in,check_out\n101,Іван Петренко,2026-06-08,2026-06-12\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="заголовок"):
        load_records(csv_file)


def test_load_records_invalid_number_contains_row_number(tmp_path: Path) -> None:
    """Перевіряє повідомлення про номер рядка та першопричину для хибного числа."""
    csv_file = tmp_path / "bad_rate.csv"
    csv_file.write_text(
        "room,guest,check_in,check_out,rate\n"
        "101,Іван Петренко,2026-06-08,2026-06-12,not_a_number\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="Рядок 2") as exc_info:
        load_records(csv_file)
    assert exc_info.value.__cause__ is not None


def test_load_records_negative_rate_and_missing_cell(tmp_path: Path) -> None:
    """Перевіряє відхилення від'ємного тарифу та відсутнього поля в рядку."""
    negative_csv = tmp_path / "negative.csv"
    negative_csv.write_text(
        "room,guest,check_in,check_out,rate\n101,Іван Петренко,2026-06-08,2026-06-12,-100.0\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="Рядок 2"):
        load_records(negative_csv)

    short_row_csv = tmp_path / "short.csv"
    short_row_csv.write_text(
        "room,guest,check_in,check_out,rate\n101,Іван Петренко,2026-06-08\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="Рядок 2"):
        load_records(short_row_csv)


def test_load_records_invalid_dates_and_missing_file(tmp_path: Path) -> None:
    """Перевіряє валідацію порядку дат і відсутнього файла."""
    bad_dates_csv = tmp_path / "dates.csv"
    bad_dates_csv.write_text(
        "room,guest,check_in,check_out,rate\n101,Іван Петренко,2026-06-12,2026-06-10,1200.0\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="check_out"):
        load_records(bad_dates_csv)

    with pytest.raises(DataError, match="Не вдалося відкрити"):
        load_records(tmp_path / "nonexistent.csv")
