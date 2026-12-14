"""Модуль завантаження та типізованого розбору CSV-файлів бронювань готелю (Варіант 14)."""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from kzp_lab06.errors import DataError

REQUIRED_FIELDS = {"room", "guest", "check_in", "check_out", "rate"}


def load_records(path: Path) -> list[dict[str, object]]:
    """Читає UTF-8 CSV-файл і перетворює рядки на словники з типізованими полями.

    Args:
        path: шлях до вхідного CSV-файлу.

    Returns:
        Список словників із ключами ``room`` (int), ``guest`` (str),
        ``check_in`` (date), ``check_out`` (date), ``rate`` (float).

    Raises:
        DataError: якщо файл недоступний, заголовок некоректний або значення в рядку хибні.
    """
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            if reader.fieldnames is None or set(reader.fieldnames) != REQUIRED_FIELDS:
                raise DataError(
                    f"Некоректний заголовок CSV: очікуються стовпці {sorted(REQUIRED_FIELDS)}"
                )

            records: list[dict[str, object]] = []
            for row_number, row in enumerate(reader, start=2):
                if None in row or any(value is None for value in row.values()):
                    raise DataError(
                        f"Рядок {row_number}: неправильна кількість полів або відсутнє значення"
                    )

                try:
                    room = int(row["room"].strip())
                    guest = row["guest"].strip()
                    check_in = date.fromisoformat(row["check_in"].strip())
                    check_out = date.fromisoformat(row["check_out"].strip())
                    rate = float(row["rate"].strip())
                except (AttributeError, KeyError, TypeError, ValueError) as error:
                    raise DataError(
                        f"Рядок {row_number}: помилка перетворення типів полів бронювання"
                    ) from error

                if not guest:
                    raise DataError(f"Рядок {row_number}: поле guest не може бути порожнім")
                if room <= 0:
                    raise DataError(f"Рядок {row_number}: поле room має бути додатним числом")
                if rate < 0:
                    raise DataError(f"Рядок {row_number}: поле rate не може бути від'ємним")
                if check_out <= check_in:
                    raise DataError(
                        f"Рядок {row_number}: дата check_out ({check_out}) "
                        f"має бути пізніше check_in ({check_in})"
                    )

                records.append(
                    {
                        "room": room,
                        "guest": guest,
                        "check_in": check_in,
                        "check_out": check_out,
                        "rate": rate,
                    }
                )
            return records
    except OSError as error:
        raise DataError(f"Не вдалося відкрити або прочитати файл: {path}") from error
