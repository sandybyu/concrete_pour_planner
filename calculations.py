"""Decimal-based concrete quantity and material cost calculations."""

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


def total_cost(order_yd3: NumericInput, price_per_yd3: NumericInput) -> Decimal:
    """Calculate material cost and round it to cents using half-up rounding."""
    order = _as_decimal(order_yd3)
    price = _as_decimal(price_per_yd3)
    return (order * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
