"""Тести завантаження CSV безпосередньо в об'єкти Booking (ЛР № 7)."""

from pathlib import Path

import pytest

from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_bookings
from kzp_lab07.models import PremiumBooking, StandardBooking


def test_load_bookings_valid_subtypes_and_quoted_comma(tmp_path: Path) -> None:
    """Перевіряє перетворення CSV у підтипи Standard/Premium та екрановану кому."""
    csv_file = tmp_path / "valid.csv"
    csv_file.write_text(
        "room,guest,check_in,check_out,rate\n"
        '102,"Коваленко, Олена",2026-06-10,2026-06-15,1500.00\n'
        "201,Іван Петренко,2026-06-05,2026-06-11,2400.00\n",
        encoding="utf-8",
    )

    bookings = load_bookings(csv_file)

    assert len(bookings) == 2
    assert isinstance(bookings[0], StandardBooking)
    assert bookings[0].guest == "Коваленко, Олена"
    assert isinstance(bookings[1], PremiumBooking)
    assert bookings[1].total_price() == 16560.0


def test_load_bookings_explicit_booking_type_column(tmp_path: Path) -> None:
    """Перевіряє пріоритет необов'язкового стовпця booking_type та відхилення хибного типу."""
    csv_file = tmp_path / "typed.csv"
    csv_file.write_text(
        "room,guest,check_in,check_out,rate,booking_type\n"
        "101,Тест,2026-06-08,2026-06-10,1000.0,premium\n"
        "202,Тест,2026-06-08,2026-06-10,3000.0,standard\n",
        encoding="utf-8",
    )

    bookings = load_bookings(csv_file)
    assert isinstance(bookings[0], PremiumBooking)
    assert isinstance(bookings[1], StandardBooking)

    bad_type = tmp_path / "bad_type.csv"
    bad_type.write_text(
        "room,guest,check_in,check_out,rate,booking_type\n"
        "101,Тест,2026-06-08,2026-06-10,1000.0,vip\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="booking_type"):
        load_bookings(bad_type)


def test_load_bookings_empty_table_and_empty_file(tmp_path: Path) -> None:
    """Перевіряє порожню таблицю (лише заголовок -> []) та повністю порожній файл."""
    header_only = tmp_path / "header_only.csv"
    header_only.write_text("room,guest,check_in,check_out,rate\n", encoding="utf-8")
    assert load_bookings(header_only) == []

    completely_empty = tmp_path / "empty.csv"
    completely_empty.write_text("", encoding="utf-8")
    with pytest.raises(DataError, match="порожній"):
        load_bookings(completely_empty)


def test_load_bookings_invalid_rows_preserve_cause_and_row_number(tmp_path: Path) -> None:
    """Перевіряє номер рядка та збереження __cause__ для пошкоджених значень CSV."""
    bad_rate = tmp_path / "bad_rate.csv"
    bad_rate.write_text(
        "room,guest,check_in,check_out,rate\n101,Іван Петренко,2026-06-08,2026-06-12,abc\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="Рядок 2") as exc_info:
        load_bookings(bad_rate)
    assert exc_info.value.__cause__ is not None

    bad_dates = tmp_path / "bad_dates.csv"
    bad_dates.write_text(
        "room,guest,check_in,check_out,rate\n101,Іван Петренко,2026-06-12,2026-06-10,1200.0\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="Рядок 2") as date_exc:
        load_bookings(bad_dates)
    assert date_exc.value.__cause__ is not None

    negative_rate = tmp_path / "negative.csv"
    negative_rate.write_text(
        "room,guest,check_in,check_out,rate\n101,Іван Петренко,2026-06-08,2026-06-12,-50.0\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="Рядок 2"):
        load_bookings(negative_rate)

    missing_col = tmp_path / "missing_col.csv"
    missing_col.write_text("room,guest,check_in\n101,Тест,2026-06-08\n", encoding="utf-8")
    with pytest.raises(DataError, match="відсутні стовпці"):
        load_bookings(missing_col)

    nan_rate = tmp_path / "nan.csv"
    nan_rate.write_text(
        "room,guest,check_in,check_out,rate\n101,Тест,2026-06-08,2026-06-10,nan\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="скінченним"):
        load_bookings(nan_rate)

    with pytest.raises(DataError, match="Не вдалося відкрити"):
        load_bookings(tmp_path / "missing.csv")
