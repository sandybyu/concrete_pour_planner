"""Decimal-based concrete quantity and material cost calculations."""

from datetime import datetime, time, timedelta
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP
from typing import Dict, List, Union


NumericInput = Union[Decimal, float, int, str]


def _as_decimal(value: NumericInput) -> Decimal:
    """Convert numeric input through its decimal text, not binary float math."""
    if isinstance(value, Decimal):
        number = value
    else:
        try:
            number = Decimal(str(value).strip())
        except (InvalidOperation, ValueError) as error:
            raise ValueError("Calculation inputs must be valid numbers.") from error

    if not number.is_finite():
        raise ValueError("Calculation inputs must be finite numbers.")
    return number


def concrete_quantities(
    length_ft: NumericInput,
    width_ft: NumericInput,
    thickness_in: NumericInput,
    waste_pct: NumericInput,
) -> Dict[str, Decimal]:
    """Calculate slab area, unrounded volumes, and order rounded up by 0.5 yd³."""
    length = _as_decimal(length_ft)
    width = _as_decimal(width_ft)
    thickness = _as_decimal(thickness_in)
    waste = _as_decimal(waste_pct)

    area_ft2 = length * width
    volume_yd3 = area_ft2 * thickness / Decimal("324")
    volume_with_waste_yd3 = (
        area_ft2 * thickness * (Decimal("100") + waste) / Decimal("32400")
    )
    half_yard_increments = (volume_with_waste_yd3 / Decimal("0.5")).to_integral_value(
        rounding=ROUND_CEILING
    )
    order_yd3 = half_yard_increments * Decimal("0.5")

    return {
        "area_ft2": area_ft2,
        "volume_yd3": volume_yd3,
        "volume_with_waste_yd3": volume_with_waste_yd3,
        "order_yd3": order_yd3,
    }


def truck_count(order_yd3: NumericInput, capacity_yd3: NumericInput) -> int:
    """Return the number of whole truckloads needed for the concrete order."""
    order = _as_decimal(order_yd3)
    capacity = _as_decimal(capacity_yd3)
    if order <= 0:
        raise ValueError("Concrete order must be greater than zero.")
    if capacity <= 0:
        raise ValueError("Truck capacity must be greater than zero.")
    return int((order / capacity).to_integral_value(rounding=ROUND_CEILING))


def final_truck_quantity(order_yd3: NumericInput, capacity_yd3: NumericInput) -> Decimal:
    """Return the final truck quantity, using full capacity for an exact load."""
    order = _as_decimal(order_yd3)
    capacity = _as_decimal(capacity_yd3)
    loads = truck_count(order, capacity)
    final_quantity = order - capacity * (loads - 1)
    return capacity if final_quantity == 0 else final_quantity


def truck_loads(order_yd3: NumericInput, capacity_yd3: NumericInput) -> List[Decimal]:
    """Return each truck quantity, with only the final truck partially filled."""
    order = _as_decimal(order_yd3)
    capacity = _as_decimal(capacity_yd3)
    loads = truck_count(order, capacity)
    return [capacity] * (loads - 1) + [
        final_truck_quantity(order, capacity)
    ]


def unloading_duration_minutes(
    quantity_yd3: NumericInput, rate_yd3_hr: NumericInput
) -> Decimal:
    """Calculate how long a truck's concrete takes to place, in minutes."""
    quantity = _as_decimal(quantity_yd3)
    rate = _as_decimal(rate_yd3_hr)
    if rate <= 0:
        raise ValueError("Placement rate must be greater than zero.")
    return quantity * Decimal("60") / rate


def arrival_interval_minutes(
    capacity_yd3: NumericInput, rate_yd3_hr: NumericInput
) -> Decimal:
    """Calculate the interval between truck arrivals, in minutes."""
    return unloading_duration_minutes(capacity_yd3, rate_yd3_hr)


def arrival_schedule(
    start_time: Union[datetime, time, str],
    order_yd3: NumericInput,
    capacity_yd3: NumericInput,
    rate_yd3_hr: NumericInput,
) -> List[Dict[str, object]]:
    """Build truck loads and arrival/unloading times, including day rollover."""
    capacity = _as_decimal(capacity_yd3)
    rate = _as_decimal(rate_yd3_hr)
    loads = truck_loads(order_yd3, capacity)
    if rate <= 0:
        raise ValueError("Placement rate must be greater than zero.")

    start = _as_datetime(start_time)

    schedule: List[Dict[str, object]] = []
    arrival = start
    for load_number, quantity in enumerate(loads, start=1):
        duration = unloading_duration_minutes(quantity, rate)
        completion = arrival + _minutes_to_timedelta(duration)
        schedule.append({
            "truck_number": load_number,
            "quantity": quantity,
            "arrival_time": format_datetime(arrival, start),
            "unloading_duration_minutes": duration,
            "unloading_completion_time": format_datetime(completion, start),
            "partial_load": quantity < capacity,
        })
        arrival = completion
    return schedule


def pour_duration_minutes(order_yd3: NumericInput, rate_yd3_hr: NumericInput) -> Decimal:
    """Calculate the total concrete placement duration, in minutes."""
    return unloading_duration_minutes(order_yd3, rate_yd3_hr)


def estimated_completion_time(
    start_time: Union[datetime, time, str],
    order_yd3: NumericInput,
    rate_yd3_hr: NumericInput,
) -> str:
    """Return formatted completion time after placing the entire order."""
    start = _as_datetime(start_time)
    duration = pour_duration_minutes(order_yd3, rate_yd3_hr)
    completion = start + _minutes_to_timedelta(duration)
    return format_datetime(completion, start)


def _minutes_to_timedelta(minutes: Decimal) -> timedelta:
    """Convert decimal minutes to datetime's microsecond resolution."""
    microseconds = (minutes * Decimal("60_000_000")).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    )
    return timedelta(microseconds=int(microseconds))


def _as_datetime(start_time: Union[datetime, time, str]) -> datetime:
    """Convert supported start time values to a datetime anchor."""
    if isinstance(start_time, datetime):
        return start_time
    if isinstance(start_time, time):
        return datetime.combine(datetime.today().date(), start_time)
    if isinstance(start_time, str):
        try:
            return datetime.strptime(
                start_time.strip().upper().replace(" ", ""), "%I:%M%p"
            )
        except ValueError as error:
            raise ValueError("Start time must be in h:mm AM/PM format.") from error
    raise TypeError("start_time must be a datetime, time, or h:mm AM/PM string.")


def format_datetime(value: datetime, start: datetime) -> str:
    """Format a time in 12-hour form and indicate days after the start day."""
    rounded = value.replace(second=0, microsecond=0)
    if value.second >= 30:
        rounded += timedelta(minutes=1)
    elapsed_days = (rounded.date() - start.date()).days
    text = rounded.strftime("%I:%M %p").lstrip("0")
    if elapsed_days == 1:
        return f"{text} (+1 day)"
    if elapsed_days > 1:
        return f"{text} (+{elapsed_days} days)"
    return text


def total_cost(order_yd3: NumericInput, price_per_yd3: NumericInput) -> Decimal:
    """Calculate material cost and round it to cents using half-up rounding."""
    order = _as_decimal(order_yd3)
    price = _as_decimal(price_per_yd3)
    return (order * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
