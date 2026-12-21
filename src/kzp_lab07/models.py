"""Об'єктна модель бронювань готелю для лабораторної роботи № 7 (Варіант 14)."""

from dataclasses import dataclass
from datetime import date
from typing import Protocol


class Billable(Protocol):
    """Описує протокол об'єктів із поліморфним розрахунком вартості проживання."""

    def total_price(self) -> float:
        """Повертає підсумкову вартість проживання з урахуванням тарифного плану."""
        ...


class Booking:
    """Базовий клас бронювання готелю з перевіреним станом."""

    def __init__(
        self,
        room: int,
        guest: str,
        check_in: date,
        check_out: date,
        rate: float,
    ) -> None:
        """Створює бронювання та перевіряє інваріанти всіх полів."""
        self.room = room
        self.guest = guest
        if not isinstance(check_in, date) or not isinstance(check_out, date):
            raise TypeError("Дати check_in та check_out мають бути об'єктами date")
        self._check_in = check_in
        self.check_out = check_out
        self.rate = rate

    @property
    def room(self) -> int:
        """Повертає номер кімнати."""
        return self._room

    @room.setter
    def room(self, value: int) -> None:
        """Встановлює додатний цілий номер кімнати."""
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Номер кімнати має бути цілим числом")
        if value <= 0:
            raise ValueError("Номер кімнати має бути додатним")
        self._room = value

    @property
    def guest(self) -> str:
        """Повертає ім'я гостя."""
        return self._guest

    @guest.setter
    def guest(self, value: str) -> None:
        """Встановлює непорожнє ім'я гостя."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Ім'я гостя не може бути порожнім")
        self._guest = value.strip()

    @property
    def check_in(self) -> date:
        """Повертає дату заїзду (лише читання)."""
        return self._check_in

    @property
    def check_out(self) -> date:
        """Повертає дату виїзду."""
        return self._check_out

    @check_out.setter
    def check_out(self, value: date) -> None:
        """Встановлює дату виїзду пізнішу за дату заїзду."""
        if not isinstance(value, date):
            raise TypeError("Дата check_out має бути об'єктом date")
        if value <= self._check_in:
            raise ValueError(
                f"Дата check_out ({value}) має бути пізніше check_in ({self._check_in})"
            )
        self._check_out = value

    @property
    def rate(self) -> float:
        """Повертає добовий тариф проживання."""
        return self._rate

    @rate.setter
    def rate(self, value: float) -> None:
        """Встановлює невід'ємний добовий тариф."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Тариф має бути числом")
        numeric = float(value)
        if numeric < 0:
            raise ValueError("Тариф не може бути від'ємним")
        self._rate = numeric

    @property
    def nights(self) -> int:
        """Обчислює кількість ночей проживання."""
        return (self._check_out - self._check_in).days

    def is_active_on(self, reference_date: date) -> bool:
        """Перевіряє, чи активне бронювання на контрольну дату."""
        return self._check_in <= reference_date < self._check_out

    def base_price(self) -> float:
        """Обчислює базову вартість проживання без надбавок."""
        return self.nights * self._rate

    def total_price(self) -> float:
        """Оголошує поліморфний розрахунок повної вартості для підтипів."""
        raise NotImplementedError

    def __str__(self) -> str:
        """Повертає короткий опис бронювання для читача."""
        return (
            f"Кімната {self.room} ({self.guest}): "
            f"{self.check_in} -> {self.check_out}, {self.rate:.2f}"
        )

    def __repr__(self) -> str:
        """Повертає діагностичне подання екземпляра."""
        return (
            f"{type(self).__name__}(room={self.room!r}, guest={self.guest!r}, "
            f"check_in={self.check_in!r}, check_out={self.check_out!r}, rate={self.rate!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Порівнює бронювання одного конкретного підтипу за повним станом."""
        if not isinstance(other, Booking):
            return NotImplemented
        return type(self) is type(other) and self.__dict__ == other.__dict__

    def __lt__(self, other: object) -> bool:
        """Впорядковує бронювання за датою заїзду, номером кімнати та гостем."""
        if not isinstance(other, Booking):
            return NotImplemented
        left_key = (self.check_in, self.room, self.guest, self.check_out, self.rate)
        right_key = (other.check_in, other.room, other.guest, other.check_out, other.rate)
        return left_key < right_key


class StandardBooking(Booking):
    """Стандартне бронювання без сервісної надбавки."""

    def total_price(self) -> float:
        """Повертає базову вартість проживання."""
        return round(self.base_price(), 2)


class PremiumBooking(Booking):
    """Преміум-бронювання із відсотковою сервісною надбавкою."""

    DEFAULT_SURCHARGE = 0.15

    def __init__(
        self,
        room: int,
        guest: str,
        check_in: date,
        check_out: date,
        rate: float,
        surcharge_rate: float = DEFAULT_SURCHARGE,
    ) -> None:
        """Створює преміум-бронювання та перевіряє коефіцієнт надбавки."""
        super().__init__(room, guest, check_in, check_out, rate)
        self.surcharge_rate = surcharge_rate

    @property
    def surcharge_rate(self) -> float:
        """Повертає частку сервісної надбавки (наприклад, 0.15 для 15%)."""
        return self._surcharge_rate

    @surcharge_rate.setter
    def surcharge_rate(self, value: float) -> None:
        """Встановлює невід'ємну частку сервісної надбавки."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Надбавка має бути числом")
        numeric = float(value)
        if numeric < 0:
            raise ValueError("Надбавка не може бути від'ємною")
        self._surcharge_rate = numeric

    def total_price(self) -> float:
        """Повертає вартість проживання з урахуванням сервісної надбавки."""
        return round(self.base_price() * (1.0 + self._surcharge_rate), 2)

    def __repr__(self) -> str:
        """Повертає діагностичне подання з коефіцієнтом надбавки."""
        return (
            f"{type(self).__name__}(room={self.room!r}, guest={self.guest!r}, "
            f"check_in={self.check_in!r}, check_out={self.check_out!r}, "
            f"rate={self.rate!r}, surcharge_rate={self.surcharge_rate!r})"
        )


@dataclass(frozen=True)
class OccupancySummary:
    """Зберігає незмінний підсумок завантаження номерів готелю."""

    reference_date: date
    total_records: int
    active_count: int
    occupied_rooms: tuple[int, ...]
    longest_stay_nights: int
    unique_guests: tuple[str, ...]
    bookings_by_rate: tuple[tuple[float, int], ...]
    total_base_cost: float
    total_nights: float
    total_price_with_surcharges: float
