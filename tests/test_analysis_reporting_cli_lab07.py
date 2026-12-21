"""Тести аналізу, сумісності звітів ЛР № 6 і ЛР № 7 та командного рядка CLI."""

from datetime import date
from pathlib import Path

import pytest

from kzp_lab06.cli import main as main_lab06
from kzp_lab07.analysis import active_bookings, summarize_bookings
from kzp_lab07.cli import main
from kzp_lab07.loader import load_bookings
from kzp_lab07.models import StandardBooking
from kzp_lab07.reporting import format_report, write_report

SAMPLE_CSV = (
    "room,guest,check_in,check_out,rate\n"
    "101,Іван Петренко,2026-06-08,2026-06-12,1200.00\n"
    '102,"Коваленко, Олена",2026-06-10,2026-06-15,1500.00\n'
    "201,Іван Петренко,2026-06-05,2026-06-11,2400.00\n"
    "202,Марія Сидоренко,2026-06-01,2026-06-10,1500.00\n"
    "301,Олег Левицький,2026-06-09,2026-06-14,3000.00\n"
    "302,Анна Бондар,2026-06-15,2026-06-20,1200.00\n"
)


def test_empty_selection_and_boundary_dates() -> None:
    """Перевіряє порожній відбір та межі дат (заїзд включно, виїзд не включно)."""
    bookings = [
        StandardBooking(101, "А", date(2026, 6, 10), date(2026, 6, 12), 1200.0),
        StandardBooking(202, "Б", date(2026, 6, 1), date(2026, 6, 10), 1500.0),
    ]

    active = active_bookings(bookings, reference_date=date(2026, 6, 10))
    assert [item.room for item in active] == [101]

    empty_summary = summarize_bookings([], reference_date=date(2026, 6, 10))
    assert empty_summary.active_count == 0
    assert empty_summary.occupied_rooms == ()
    assert empty_summary.longest_stay_nights == 0
    assert empty_summary.total_price_with_surcharges == 0.0


def test_report_matches_lab06_and_adds_oop_total(tmp_path: Path) -> None:
    """Перевіряє повний збіг перших 13 рядків звіту ЛР № 6 та ЛР № 7 на тому самому CSV."""
    csv_file = tmp_path / "input.csv"
    csv_file.write_text(SAMPLE_CSV, encoding="utf-8")
    lab06_out = tmp_path / "summary_lab06.txt"
    ref_date = date(2026, 6, 10)

    assert main_lab06([str(csv_file), str(lab06_out), "--reference-date", "2026-06-10"]) == 0
    lab06_text = lab06_out.read_text(encoding="utf-8")
    lab07_summary = summarize_bookings(load_bookings(csv_file), reference_date=ref_date)
    lab07_text = format_report(lab07_summary)

    lab06_lines = lab06_text.splitlines()
    lab07_lines = lab07_text.splitlines()
    assert len(lab06_lines) == 13
    assert lab07_lines[:13] == lab06_lines
    assert lab07_lines[13] == "Загальна вартість із надбавками (OOP total_price): 46110.00"

    saved_path = write_report(tmp_path / "nested" / "report.txt", lab07_text)
    assert saved_path.read_text(encoding="utf-8") == lab07_text


def test_cli_success_and_error_exit_codes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Перевіряє коди завершення CLI (0 для успіху, 2 для пошкодженого CSV або дати)."""
    valid_csv = tmp_path / "valid.csv"
    valid_csv.write_text(SAMPLE_CSV, encoding="utf-8")
    out_ok = tmp_path / "out" / "summary.txt"

    assert main([str(valid_csv), str(out_ok), "--reference-date", "2026-06-10"]) == 0
    content = out_ok.read_text(encoding="utf-8")
    assert "Активних бронювань (завантаження): 4" in content
    assert "46110.00" in content

    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text(
        "room,guest,check_in,check_out,rate\nxyz,Іван Петренко,2026-06-08,2026-06-12,1200.0\n",
        encoding="utf-8",
    )
    out_bad = tmp_path / "bad_summary.txt"
    assert main([str(bad_csv), str(out_bad)]) == 2
    assert "Рядок 2" in capsys.readouterr().err
    assert not out_bad.exists()

    assert main([str(valid_csv), str(out_bad), "--reference-date", "not-a-date"]) == 2
    assert "YYYY-MM-DD" in capsys.readouterr().err
