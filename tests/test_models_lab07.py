"""Тести об'єктної моделі бронювань, @property, dataclass, dunder-методів і протоколу."""

import dataclasses
from datetime import date

import pytest

from kzp_lab07.analysis import sort_bookings, total_revenue
from kzp_lab07.models import OccupancySummary, PremiumBooking, StandardBooking


class CustomFee:
    """Сторонній об'єкт без наслідування від Booking, що реалізує протокол Billable."""

    def __init__(self, amount: float) -> None:
        self.amount = amount

    def total_price(self) -> float:
        """Повертає фіксовану вартість додаткової послуги."""
        return self.amount


def test_booking_properties_valid_and_boundary_values() -> None:
    """Перевіряє коректні, нульові, граничні значення та відхилення хибних даних у setter."""
    booking = StandardBooking(1, "  Олег Левицький  ", date(2026, 6, 8), date(2026, 6, 12), 0.0)

    assert booking.room == 1
    assert booking.guest == "Олег Левицький"
    assert booking.rate == 0.0
    assert booking.nights == 4

    booking.rate = 0.01
    assert booking.rate == 0.01

    with pytest.raises(ValueError):
        booking.room = 0
    with pytest.raises(ValueError):
        booking.room = True
    with pytest.raises(ValueError):
        booking.guest = "   "
    with pytest.raises(ValueError):
        booking.rate = -0.01
    with pytest.raises(ValueError):
        booking.rate = True
    with pytest.raises(ValueError):
        booking.check_out = date(2026, 6, 8)
    with pytest.raises(ValueError):
        booking.check_out = date(2026, 6, 7)
    with pytest.raises(AttributeError):
        booking.check_in = date(2026, 6, 1)


def test_subtypes_total_price_and_surcharge_setter() -> None:
    """Перевіряє різні формули total_price() для StandardBooking та PremiumBooking."""
    standard = StandardBooking(101, "Іван Петренко", date(2026, 6, 8), date(2026, 6, 10), 1000.0)
    premium = PremiumBooking(101, "Іван Петренко", date(2026, 6, 8), date(2026, 6, 10), 1000.0)

    assert standard.total_price() == 2000.0
    assert premium.total_price() == 2300.0
    assert standard.total_price() != premium.total_price()

    premium.surcharge_rate = 0.0
    assert premium.total_price() == premium.base_price()

    with pytest.raises(ValueError):
        premium.surcharge_rate = -0.1


def test_duck_typing_total_revenue_uses_protocol() -> None:
    """Перевіряє роботу total_revenue() з підтипами та стороннім Billable-об'єктом."""
    items = [
        StandardBooking(101, "А", date(2026, 6, 1), date(2026, 6, 3), 1000.0),
        PremiumBooking(201, "Б", date(2026, 6, 1), date(2026, 6, 3), 1000.0),
        CustomFee(250.0),
    ]

    assert total_revenue(items) == 4550.0
    assert total_revenue([]) == 0.0


def test_special_methods_eq_str_repr_and_sorting() -> None:
    """Перевіряє __str__, __repr__, __eq__ (дублікат/різний тип/чужий тип) і впорядкування."""
    first = StandardBooking(101, "Іван Петренко", date(2026, 6, 8), date(2026, 6, 12), 1200.0)
    duplicate = StandardBooking(101, "Іван Петренко", date(2026, 6, 8), date(2026, 6, 12), 1200.0)
    as_premium = PremiumBooking(101, "Іван Петренко", date(2026, 6, 8), date(2026, 6, 12), 1200.0)
    earlier = StandardBooking(301, "Олег Левицький", date(2026, 6, 5), date(2026, 6, 7), 1500.0)
    same_day_room = StandardBooking(102, "А", date(2026, 6, 8), date(2026, 6, 10), 1200.0)

    assert first == duplicate
    assert first != as_premium
    assert first.__eq__("не бронювання") is NotImplemented
    assert (first == "не бронювання") is False

    assert str(first) == "Кімната 101 (Іван Петренко): 2026-06-08 -> 2026-06-12, 1200.00"
    assert "StandardBooking(room=101" in repr(first)
    assert "surcharge_rate=0.15" in repr(as_premium)

    assert sort_bookings([same_day_room, first, earlier]) == [earlier, first, same_day_room]


def test_occupancy_summary_dataclass_is_immutable() -> None:
    """Перевіряє створення, рівність та незмінність frozen @dataclass OccupancySummary."""
    summary_a = OccupancySummary(
        reference_date=date(2026, 6, 10),
        total_records=2,
        active_count=2,
        occupied_rooms=(101, 201),
        longest_stay_nights=5,
        unique_guests=("А", "Б"),
        bookings_by_rate=((1200.0, 1), (2400.0, 1)),
        total_base_cost=10000.0,
        total_nights=5.0,
        total_price_with_surcharges=10750.0,
    )
    summary_b = OccupancySummary(
        reference_date=date(2026, 6, 10),
        total_records=2,
        active_count=2,
        occupied_rooms=(101, 201),
        longest_stay_nights=5,
        unique_guests=("А", "Б"),
        bookings_by_rate=((1200.0, 1), (2400.0, 1)),
        total_base_cost=10000.0,
        total_nights=5.0,
        total_price_with_surcharges=10750.0,
    )

    assert summary_a == summary_b
    with pytest.raises(dataclasses.FrozenInstanceError):
        summary_a.active_count = 3
