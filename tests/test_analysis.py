"""Тести функцій аналізу бронювань для Варіанту 14."""

from __future__ import annotations

from datetime import date

import pytest

from kzp_lab06.analysis import active_bookings, bookings_by_rate, summarize, unique_guests


def _sample_records() -> list[dict[str, object]]:
    return [
        {
            "room": 101,
            "guest": "Іван Петренко",
            "check_in": date(2026, 6, 8),
            "check_out": date(2026, 6, 12),
            "rate": 1200.0,
        },
        {
            "room": 201,
            "guest": "Іван Петренко",
            "check_in": date(2026, 6, 10),
            "check_out": date(2026, 6, 16),
            "rate": 2400.0,
        },
        {
            "room": 202,
            "guest": "Марія Сидоренко",
            "check_in": date(2026, 6, 1),
            "check_out": date(2026, 6, 10),
            "rate": 1200.0,
        },
    ]


def test_active_bookings_and_boundary_dates() -> None:
    """Перевіряє відбір активних бронювань включно з датою заїзду та без дати виїзду."""
    records = _sample_records()
    selected = active_bookings(records, reference_date=date(2026, 6, 10))

    assert [r["room"] for r in selected] == [101, 201]


def test_unique_guests_and_bookings_by_rate_deterministic() -> None:
    """Перевіряє множину унікальних гостей та детермінований словник за тарифами."""
    records = _sample_records()

    assert unique_guests(records) == {"Іван Петренко", "Марія Сидоренко"}
    assert list(bookings_by_rate(records).items()) == [(1200.0, 2), (2400.0, 1)]


def test_summarize_with_args_defaults_and_kwargs() -> None:
    """Перевіряє summarize із типовим параметром, *args, **kwargs та невідомою метрикою."""
    records = _sample_records()
    result = summarize(
        records,
        "nights",
        "total_cost",
        nights="Ночі",
        total_cost="Вартість",
    )

    assert result["active_count"] == 2
    assert result["occupied_rooms_count"] == 2
    assert result["longest_stay_nights"] == 6
    assert result["Ночі"] == 10.0
    assert result["Вартість"] == 19200.0

    with pytest.raises(ValueError, match="Невідома метрика"):
        summarize(records, "unknown_metric")


def test_summarize_empty_selection() -> None:
    """Перевіряє поведінку підсумку, коли на задану дату немає активних бронювань."""
    records = _sample_records()
    result = summarize(records, "nights", reference_date=date(2026, 12, 31))

    assert result["active_count"] == 0
    assert result["longest_stay_nights"] == 0
    assert result["unique_guests"] == set()
    assert result["bookings_by_rate"] == {}
    assert result["nights"] == 0.0
