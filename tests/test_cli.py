"""Тести командного рядка (CLI) та кодів завершення."""

from __future__ import annotations

from pathlib import Path

import pytest

from kzp_lab06.cli import main


def test_cli_success_returns_zero(tmp_path: Path) -> None:
    """Перевіряє успішний запуск CLI та створення файлу звіту з кодом 0."""
    input_csv = tmp_path / "input.csv"
    output_txt = tmp_path / "out" / "summary.txt"
    input_csv.write_text(
        "room,guest,check_in,check_out,rate\n101,Іван Петренко,2026-06-08,2026-06-12,1200.0\n",
        encoding="utf-8",
    )

    exit_code = main([str(input_csv), str(output_txt), "--reference-date", "2026-06-10"])

    assert exit_code == 0
    assert output_txt.exists()
    content = output_txt.read_text(encoding="utf-8")
    assert "Активних бронювань (завантаження): 1" in content


def test_cli_corrupted_csv_returns_nonzero(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Перевіряє ненульовий код завершення та повідомлення в stderr для битого CSV."""
    bad_csv = tmp_path / "bad.csv"
    output_txt = tmp_path / "summary.txt"
    bad_csv.write_text(
        "room,guest,check_in,check_out,rate\nabc,Іван Петренко,2026-06-08,2026-06-12,1200.0\n",
        encoding="utf-8",
    )

    exit_code = main([str(bad_csv), str(output_txt)])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Рядок 2" in captured.err
    assert not output_txt.exists()
