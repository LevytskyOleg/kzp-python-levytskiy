# Обробка даних бронювань готелю засобами Python (ЛР № 6–7, Варіант 14)

Репозиторій містить дві сумісні реалізації обробки CSV-даних бронювань готелю (`data/input.csv`):
* `kzp_lab06` — процедурно-функціональна модель на словниках `dict[str, object]`.
* `kzp_lab07` — об'єктно-орієнтована модель із базовим класом `Booking`, підтипами `StandardBooking` та `PremiumBooking`, протоколом `Billable` (`typing.Protocol`) та незмінним `@dataclass(frozen=True)` `OccupancySummary`.

## Структура проєкту

* `src/kzp_lab07/errors.py` — власний виняток `DataError(ValueError)`.
* `src/kzp_lab07/models.py` — протокол `Billable`, класи `Booking`, `StandardBooking`, `PremiumBooking` (`@property`, setter-валідація, `__str__`, `__repr__`, `__eq__`, `__lt__`) та `OccupancySummary`.
* `src/kzp_lab07/loader.py` — читання CSV (UTF-8, `newline=""`) та перетворення рядків безпосередньо в об'єкти підтипів через `build_booking`.
* `src/kzp_lab07/analysis.py` — чисті функції аналізу (`active_bookings`, `sort_bookings`, `total_revenue`, `summarize_bookings`) без перевірки конкретних підтипів.
* `src/kzp_lab07/reporting.py` — детерміноване форматування звіту (сумісне з ЛР № 6 + поліморфний рядок `total_price()`) і запис у UTF-8 через `with` та `Path.open`.
* `src/kzp_lab07/cli.py` — консольний інтерфейс із кодами завершення `0` (успіх) та `2` (очікувана помилка даних).
* `src/kzp_lab06/` — збережена реалізація попередньої роботи для перевірки зворотної сумісності.
* `tests/` — тести `pytest` для обох лабораторних робіт.

## Правило вибору підтипу

* Якщо в CSV присутній необов'язковий стовпець `booking_type` (`standard` або `premium`), використовується він.
* Якщо CSV має базовий 5-колонковий формат (`room,guest,check_in,check_out,rate`), при `rate >= 2000.0` створюється `PremiumBooking` (сервісна надбавка `+15%`), інакше — `StandardBooking` (без надбавки).

## Встановлення та запуск

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[dev]"
```

Запуск CLI для ЛР № 7:
```bash
kzp-lab07 data/input.csv reports/summary_lab07.txt --reference-date 2026-06-10
python -m kzp_lab07.cli data/input.csv reports/summary_lab07.txt --reference-date 2026-06-10
```

## Перевірка якості та збірка

```bash
python -m pytest
ruff check
ruff format --check
python -m build --wheel
```