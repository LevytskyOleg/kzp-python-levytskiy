"""Чисті функції аналізу об'єктів бронювань без прив'язки до підтипів і файлів."""

from collections.abc import Sequence
from datetime import date

from kzp_lab07.models import Billable, Booking, OccupancySummary

DEFAULT_REFERENCE_DATE = date(2026, 6, 10)


def active_bookings(
    bookings: Sequence[Booking],
    reference_date: date = DEFAULT_REFERENCE_DATE,
) -> list[Booking]:
    """Повертає бронювання, активні на контрольну дату."""
    return [booking for booking in bookings if booking.is_active_on(reference_date)]


def sort_bookings(bookings: Sequence[Booking]) -> list[Booking]:
    """Повертає новий список бронювань у природному порядку (Booking.__lt__)."""
    return sorted(bookings)


def total_revenue(items: Sequence[Billable]) -> float:
    """Обчислює сумарну вартість об'єктів через протокол Billable без перевірки класів."""
    return round(sum(item.total_price() for item in items), 2)


def summarize_bookings(
    bookings: Sequence[Booking],
    reference_date: date = DEFAULT_REFERENCE_DATE,
) -> OccupancySummary:
    """Формує незмінний підсумок завантаження номерів на задану дату."""
    active = active_bookings(bookings, reference_date=reference_date)
    occupied_rooms = tuple(sorted({booking.room for booking in active}))
    unique_guests = tuple(sorted({booking.guest for booking in active}))
    rates = sorted({booking.rate for booking in active})
    bookings_by_rate = tuple(
        (rate, sum(1 for booking in active if booking.rate == rate)) for rate in rates
    )
    longest_stay = max((booking.nights for booking in active), default=0)
    total_base = round(sum(booking.base_price() for booking in active), 2)
    total_nights = round(sum(float(booking.nights) for booking in active), 2)
    total_with_surcharges = total_revenue(active)

    return OccupancySummary(
        reference_date=reference_date,
        total_records=len(bookings),
        active_count=len(active),
        occupied_rooms=occupied_rooms,
        longest_stay_nights=longest_stay,
        unique_guests=unique_guests,
        bookings_by_rate=bookings_by_rate,
        total_base_cost=total_base,
        total_nights=total_nights,
        total_price_with_surcharges=total_with_surcharges,
    )
