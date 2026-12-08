"""Tkinter results summary for the Concrete Pour Planner."""

import tkinter as tk
from tkinter import ttk
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


CONCRETE_GRAY = "#d9d9d6"
CHARCOAL = "#2f2f2f"
SAFETY_YELLOW = "#f2b705"
WHITE = "#ffffff"
COLD_BLUE = "#1f77b4"
HOT_RED = "#c62828"
NORMAL_GREEN = "#2e7d32"

SECTION_FONT = ("Segoe UI", 12, "bold")
TEXT_FONT = ("Segoe UI", 10)
VALUE_FONT = ("Segoe UI", 10, "bold")

_parent = None
_value_labels = {}
_schedule_tree = None
_weather_label = None


def _decimal(value):
    """Convert a numeric view value without using the binary float value for display."""
    if isinstance(value, Decimal):
        return value
    if value is None:
        return None
    try:
        return Decimal(str(value).strip())
    except (InvalidOperation, AttributeError, ValueError):
        return None


def _format_decimal(value, places, grouping=False):
    number = _decimal(value)
    if number is None:
        return "—"
    quantum = Decimal("1").scaleb(-places)
    try:
        grouping_option = "," if grouping else ""
        return format(
            number.quantize(quantum, rounding=ROUND_HALF_UP),
            f"{grouping_option}.{places}f",
        )
    except InvalidOperation:
        return "—"


def _format_area(value):
    number = _decimal(value)
    if number is None:
        return "—"
    if number == number.to_integral_value():
        return format(number.quantize(Decimal("1")), ",")
    return format(number.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), ",.2f")


def _format_whole(value):
    number = _decimal(value)
    if number is None:
        return "—"
    try:
        return str(int(number.quantize(Decimal("1"), rounding=ROUND_HALF_UP)))
    except (InvalidOperation, ValueError):
        return "—"


def _first_result(results, *keys):
    for key in keys:
        if key in results:
            return results[key]
    return None


def create_results_view(parent):
    """Create the compact results summary inside the app's existing results frame."""
    global _parent
    global _schedule_tree
    global _weather_label
    _parent = parent

    for widget in parent.winfo_children():
        widget.destroy()

    parent.configure(bg=CONCRETE_GRAY)

    header = tk.Label(
        parent,
        text="Pour Summary",
        font=SECTION_FONT,
        bg=SAFETY_YELLOW,
        fg=CHARCOAL,
        pady=3,
    )
    header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 5))

    rows = [
        ("Slab area", "area_ft2", " ft²"),
        ("Concrete volume", "volume_yd3", " yd³"),
        ("Volume with waste", "volume_with_waste_yd3", " yd³"),
        ("Concrete order", "order_yd3", " yd³"),
        ("Truck loads", "truck_count", ""),
        ("Truck arrival interval", "arrival_interval", " minutes"),
        ("Pour duration", "pour_duration", " minutes"),
        ("Estimated completion", "completion_time", ""),
        ("Total concrete cost", "cost", ""),
    ]

    _value_labels.clear()
    for row, (label_text, result_key, unit) in enumerate(rows, start=1):
        label = tk.Label(
            parent,
            text=f"{label_text}:",
            font=TEXT_FONT,
            bg=CONCRETE_GRAY,
            fg=CHARCOAL,
        )
        label.grid(row=row, column=0, sticky="w", padx=(0, 4), pady=1)

        value = tk.Label(
            parent,
            text="—",
            font=VALUE_FONT,
            bg=CONCRETE_GRAY,
            fg=CHARCOAL,
            anchor="e",
            justify="right",
        )
        value.grid(row=row, column=1, sticky="e", pady=1)
        _value_labels[result_key] = (value, unit)

    parent.columnconfigure(0, weight=1)
    parent.columnconfigure(1, weight=1)

    schedule_header = tk.Label(
        parent,
        text="Truck Arrival Schedule",
        font=SECTION_FONT,
        bg=SAFETY_YELLOW,
        fg=CHARCOAL,
        pady=3,
    )
    schedule_header.grid(row=11, column=0, columnspan=2, sticky="ew", pady=(7, 3))

    table_frame = tk.Frame(parent, bg=CONCRETE_GRAY)
    table_frame.grid(row=12, column=0, columnspan=2, sticky="nsew")
    table_frame.columnconfigure(0, weight=1)

    style = ttk.Style(parent)
    style.configure(
        "PourSchedule.Treeview",
        background=WHITE,
        fieldbackground=WHITE,
        foreground=CHARCOAL,
        rowheight=20,
        font=TEXT_FONT,
    )
    style.configure(
        "PourSchedule.Treeview.Heading",
        background=SAFETY_YELLOW,
        foreground=CHARCOAL,
        font=TEXT_FONT,
    )
    style.map(
        "PourSchedule.Treeview",
        background=[("selected", SAFETY_YELLOW)],
        foreground=[("selected", CHARCOAL)],
    )

    _schedule_tree = ttk.Treeview(
        table_frame,
        columns=("truck", "arrival", "quantity", "partial"),
        show="headings",
        height=5,
        style="PourSchedule.Treeview",
    )
    _schedule_tree.heading("truck", text="Truck")
    _schedule_tree.heading("arrival", text="Arrival")
    _schedule_tree.heading("quantity", text="Concrete (yd³)")
    _schedule_tree.heading("partial", text="Partial")

    _schedule_tree.column("truck", width=45, minwidth=45, anchor="center")
    _schedule_tree.column("arrival", width=110, minwidth=110, anchor="center")
    _schedule_tree.column("quantity", width=100, minwidth=100, anchor="e")
    _schedule_tree.column("partial", width=65, minwidth=65, anchor="center")
    _schedule_tree.grid(row=0, column=0, sticky="nsew")

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=_schedule_tree.yview,
    )
    scrollbar.grid(row=0, column=1, sticky="ns")
    _schedule_tree.configure(yscrollcommand=scrollbar.set)

    _weather_label = tk.Label(
        parent,
        text="—",
        font=TEXT_FONT,
        bg=CONCRETE_GRAY,
        fg=CHARCOAL,
        anchor="center",
        justify="center",
        padx=6,
        pady=4,
        wraplength=340,
    )
    _weather_label.grid(row=13, column=0, columnspan=2, sticky="ew", pady=(5, 0))

    clear_results()
    return parent


def show_results(results):
    """Display one plan_pour result dictionary in the two-column summary."""
    if not isinstance(results, dict):
        raise TypeError("results must be a dictionary")

    area = _first_result(results, "area_ft2")
    volume = _first_result(results, "volume_yd3")
    waste_volume = _first_result(results, "volume_with_waste_yd3")
    order = _first_result(results, "order_yd3")
    truck_count = _first_result(results, "truck_count")
    arrival_interval = _first_result(results, "arrival_interval", "arrival_interval_minutes")
    pour_duration = _first_result(results, "pour_duration", "pour_duration_minutes")
    completion = _first_result(results, "completion_time")
    cost = _first_result(results, "cost", "total_cost")
    weather_message = _first_result(results, "weather_message")

    values = {
        "area_ft2": f"{_format_area(area)} ft²",
        "volume_yd3": f"{_format_decimal(volume, 2)} yd³",
        "volume_with_waste_yd3": f"{_format_decimal(waste_volume, 2)} yd³",
        "order_yd3": f"{_format_decimal(order, 2)} yd³",
        "truck_count": _format_whole(truck_count),
        "arrival_interval": f"{_format_whole(arrival_interval)} minutes",
        "pour_duration": f"{_format_whole(pour_duration)} minutes",
        "completion_time": str(completion) if completion is not None else "—",
        "cost": f"${_format_decimal(cost, 2, grouping=True)}",
    }

    for key, (label, unit) in _value_labels.items():
        text = values[key]
        if unit == "":
            label.configure(text=text)
        else:
            label.configure(text=text)

    if _schedule_tree is not None:
        _schedule_tree.delete(*_schedule_tree.get_children())
        schedule = results.get("schedule", [])
        if isinstance(schedule, list):
            for row in schedule:
                if not isinstance(row, dict):
                    continue
                truck_number = row.get("truck_number", "")
                arrival_time = row.get("arrival_time", "—")
                quantity = _format_decimal(row.get("quantity"), 2)
                quantity_text = "—" if quantity == "—" else f"{quantity}"
                partial_load = row.get("partial_load", False)
                partial_text = "Yes" if partial_load else ""
                _schedule_tree.insert(
                    "",
                    "end",
                    values=(truck_number, arrival_time, quantity_text, partial_text),
                )

    if _weather_label is not None:
        if weather_message is None:
            _weather_label.configure(
                text="—",
                bg=CONCRETE_GRAY,
                fg=CHARCOAL,
            )
        else:
            weather_text = str(weather_message)
            weather_lower = weather_text.lower()
            if "cold" in weather_lower:
                weather_color = COLD_BLUE
            elif "hot" in weather_lower:
                weather_color = HOT_RED
            else:
                weather_color = NORMAL_GREEN
            _weather_label.configure(
                text=weather_text,
                bg=weather_color,
                fg=WHITE,
            )


def clear_results():
    """Clear all displayed result values."""
    for label, _unit in _value_labels.values():
        label.configure(text="—")
    if _schedule_tree is not None:
        _schedule_tree.delete(*_schedule_tree.get_children())
    if _weather_label is not None:
        _weather_label.configure(
            text="—",
            bg=CONCRETE_GRAY,
            fg=CHARCOAL,
        )
