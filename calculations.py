"""Decimal-based concrete quantity and material cost calculations."""

import re
from datetime import datetime, time, timedelta
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_UP
from typing import Dict, List, Union


NumericInput = Union[Decimal, float, int, str]
INPUT_LABELS = {
    "length_ft": "Slab length (ft)",
    "width_ft": "Slab width (ft)",
    "thickness_in": "Slab thickness (in)",
    "waste_pct": "Waste allowance (%)",
    "truck_capacity_yd3": "Truck capacity (yd³)",
    "placement_rate_yd3_hr": "Placement rate (yd³/hr)",
    "start_time": "Start time (h:mm AM/PM)",
    "temperature_f": "Air temperature (°F)",
    "price_per_yd3": "Concrete price ($/yd³)",
}


class InputError(ValueError):
    """A user input error that identifies the invalid input box."""

    def __init__(self, field_name: str, message: str) -> None:
        self.field_name = field_name
        self.message = message
        super().__init__(f"{field_name}: {message}")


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


def parse_number(
    text: NumericInput,
    field_name: str,
    minimum: NumericInput,
    maximum: NumericInput,
    allow_minimum: bool,
) -> Decimal:
    """Parse a finite number and reject values outside its inclusive limits."""
    if text is None or not str(text).strip():
        raise InputError(field_name, "A value is required.")

    if field_name == INPUT_LABELS["waste_pct"] and "%" in str(text):
        raise InputError(
            field_name,
            "Please enter the waste percentage as a number without the % symbol (example: 10).",
        )
    if field_name == INPUT_LABELS["price_per_yd3"] and "$" in str(text):
        raise InputError(
            field_name,
            "Please enter the concrete price as a number without the $ symbol (example: 165).",
        )

    try:
        value = _as_decimal(text)
    except ValueError as error:
        raise InputError(field_name, "Enter a finite number.") from error

    lower_bound = _as_decimal(minimum)
    upper_bound = _as_decimal(maximum)
    below_minimum = value < lower_bound if allow_minimum else value <= lower_bound
    if below_minimum or value > upper_bound:
        lower_rule = "at least" if allow_minimum else "greater than"
        raise InputError(
            field_name,
            f"Value must be {lower_rule} {lower_bound} and no more than {upper_bound}.",
        )
    return value


def parse_start_time(text: str) -> int:
    """Parse a 12-hour clock time and return minutes after midnight."""
    field_name = INPUT_LABELS["start_time"]
    if not isinstance(text, str) or not text.strip():
        raise InputError(field_name, "Enter a start time in h:mm AM/PM format.")

    match = re.fullmatch(
        r"(1[0-2]|0?[1-9]):([0-5]\d)\s*(AM|PM)",
        text.strip(),
        flags=re.IGNORECASE,
    )
    if match is None:
        raise InputError(field_name, "Enter a valid 12-hour time, such as 7:00 AM.")

    hour = int(match.group(1)) % 12
    minute = int(match.group(2))
    if match.group(3).upper() == "PM":
        hour += 12
    return hour * 60 + minute


def weather_status(temperature_f: NumericInput) -> str:
    """Return the weather category: cold, normal, or hot."""
    temperature = parse_number(
        temperature_f,
        INPUT_LABELS["temperature_f"],
        Decimal("-20"),
        Decimal("120"),
        allow_minimum=True,
    )
    if temperature < Decimal("40"):
        return "cold"
    if temperature >= Decimal("90"):
        return "hot"
    return "normal"


def weather_message(temperature_f: NumericInput) -> str:
    """Return simplified cold, normal, or hot planning guidance."""
    status = weather_status(temperature_f)
    safety_note = (
        " These are simplified planning warnings, not a determination that a pour is safe."
    )
    if status == "cold":
        return (
            "Cold weather warning. Consider cold-weather placement and curing "
            f"precautions.{safety_note}"
        )
    if status == "hot":
        return (
            "Hot weather warning. Consider hot-weather placement and curing "
            f"precautions.{safety_note}"
        )
    return f"No temperature warning.{safety_note}"


def plan_pour(inputs: Dict[str, NumericInput]) -> Dict[str, object]:
    """Validate inputs and return results without depending on Tkinter.

    Inputs use the agreed keys: ``length_ft``, ``width_ft``, ``thickness_in``,
    ``waste_pct``, ``truck_capacity_yd3``, ``placement_rate_yd3_hr``,
    ``start_time``, ``temperature_f``, and ``price_per_yd3``.

    Existing result-view keys are preserved: ``area_ft2``, ``volume_yd3``,
    ``volume_with_waste_yd3``, ``order_yd3``, ``truck_count``,
    ``arrival_interval`` (minutes), ``pour_duration`` (minutes),
    ``completion_time``, ``cost`` (dollars), ``weather_message``, and
    ``schedule``. The complete result also includes
    ``final_truck_quantity_yd3`` and ``weather_status`` (``cold``, ``normal``,
    or ``hot``). Schedule rows retain ``truck_number``, ``quantity`` (yd³),
    ``arrival_time``, and ``partial_load``, with
    ``unloading_duration_minutes`` and ``unloading_completion_time``.

    Example app.py usage, after importing ``InputError`` and ``plan_pour`` and
    collecting the existing input boxes:

        inputs = {
            "length_ft": boxes["Slab length (ft)"].get(),
            "width_ft": boxes["Slab width (ft)"].get(),
            "thickness_in": boxes["Slab thickness (in)"].get(),
            "waste_pct": boxes["Waste allowance (%)"].get(),
            "truck_capacity_yd3": boxes["Truck capacity (yd³)"].get(),
            "placement_rate_yd3_hr": boxes["Placement rate (yd³/hr)"].get(),
            "start_time": boxes["Start time (h:mm AM/PM)"].get(),
            "temperature_f": boxes["Air temperature (°F)"].get(),
            "price_per_yd3": boxes["Concrete price ($/yd³)"].get(),
        }
        try:
            results = plan_pour(inputs)
        except InputError as error:
            messagebox.showerror("Invalid input", str(error))
        else:
            area = results["area_ft2"]
            schedule = results["schedule"]

    Raises ``InputError`` (a ``ValueError``) with ``field_name`` and ``message``
    when a required input is missing, invalid, or outside its allowed range.
    """
    if not isinstance(inputs, dict):
        raise InputError("Inputs", "Provide a dictionary of input values.")

    numeric_rules = {
        "length_ft": (Decimal("0"), Decimal("1000"), False),
        "width_ft": (Decimal("0"), Decimal("1000"), False),
        "thickness_in": (Decimal("0"), Decimal("48"), False),
        "waste_pct": (Decimal("0"), Decimal("25"), True),
        "truck_capacity_yd3": (Decimal("0"), Decimal("15"), False),
        "placement_rate_yd3_hr": (Decimal("0"), Decimal("200"), False),
        "temperature_f": (Decimal("-20"), Decimal("120"), True),
        "price_per_yd3": (Decimal("0"), Decimal("1000"), False),
    }
    checked: Dict[str, Decimal] = {}
    start_minutes = 0

    for key in INPUT_LABELS:
        field_name = INPUT_LABELS[key]
        if key not in inputs:
            raise InputError(field_name, "This input is required.")
        if key == "start_time":
            start_minutes = parse_start_time(inputs[key])
            continue

        minimum, maximum, allow_minimum = numeric_rules[key]
        checked[key] = parse_number(
            inputs[key],
            field_name,
            minimum,
            maximum,
            allow_minimum,
        )

    quantities = concrete_quantities(
        checked["length_ft"],
        checked["width_ft"],
        checked["thickness_in"],
        checked["waste_pct"],
    )
    order = quantities["order_yd3"]
    capacity = checked["truck_capacity_yd3"]
    rate = checked["placement_rate_yd3_hr"]
    start_datetime = datetime.combine(
        datetime(2000, 1, 1).date(),
        time(hour=start_minutes // 60, minute=start_minutes % 60),
    )
    schedule = arrival_schedule(
        start_datetime,
        order,
        capacity,
        rate,
    )
    temperature = checked["temperature_f"]
    return {
        **quantities,
        "truck_count": len(schedule),
        "final_truck_quantity_yd3": final_truck_quantity(order, capacity),
        "arrival_interval": arrival_interval_minutes(capacity, rate),
        "schedule": schedule,
        "pour_duration": pour_duration_minutes(order, rate),
        "completion_time": estimated_completion_time(start_datetime, order, rate),
        "weather_status": weather_status(temperature),
        "weather_message": weather_message(temperature),
        "cost": total_cost(order, checked["price_per_yd3"]),
    }
