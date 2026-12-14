"""Тести форматування та запису звіту у файл UTF-8."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from kzp_lab06.analysis import summarize
from kzp_lab06.reporting import format_report, write_report


def test_format_and_write_report_utf8(tmp_path: Path) -> None:
    """Перевіряє стабільний порядок рядків і коректний запис кирилиці в UTF-8."""
    records = [
        {
            "room": 301,
            "guest": "Олег Левицький",
            "check_in": date(2026, 6, 9),
            "check_out": date(2026, 6, 14),
            "rate": 3000.0,
        },
        {
            "room": 102,
            "guest": "Анна Бондар",
            "check_in": date(2026, 6, 10),
            "check_out": date(2026, 6, 12),
            "rate": 1500.0,
        },
    ]
    summary = summarize(records)
    text = format_report(summary)

    output_file = tmp_path / "nested" / "report.txt"
    write_report(output_file, text)

    saved = output_file.read_text(encoding="utf-8")
    assert saved == text
    assert "Унікальні гості (2): Анна Бондар, Олег Левицький" in saved
    assert saved.index("1500.00: 1") < saved.index("3000.00: 1")
