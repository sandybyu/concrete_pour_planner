# Concrete Pour Planner

## Purpose

Ordering concrete for a slab takes several hand calculations. You have to find the volume, change inches to feet and cubic feet to cubic yards, add extra for waste, and figure out how many trucks to order and when they should arrive. If the order is too small, the crew has to wait for another truck and the concrete can form a cold joint. If the order is too big, the extra concrete is wasted money. The Concrete Pour Planner does these calculations in one place so a contractor can plan a pour in a few minutes.

## Users

- Small contractors and site superintendents who plan slab pours.
- Construction management students who are learning how to plan a pour.
- They know how to measure a slab, and they know the price per cubic yard from their supplier.
- They do not want to do unit conversions and truck scheduling by hand.

## Inputs

| Input | Unit | Example | Rule |
| --- | --- | --- | --- |
| Slab length | ft | 40 | more than 0, up to 1,000 |
| Slab width | ft | 30 | more than 0, up to 1,000 |
| Slab thickness | in | 4 | more than 0, up to 48 |
| Waste allowance | % | 10 | 0 to 25 |
| Truck capacity | yd³ | 10 | more than 0, up to 15 |
| Placement rate | yd³/hr | 30 | more than 0, up to 200 |
| Start time | h:mm or hh:mm AM/PM | 7:00 AM | a valid 12-hour time |
| Air temperature | °F | 75 | -20 to 120 |
| Concrete price | $/yd³ | 165 | more than 0, up to 1,000 |

Ranges include their endpoints. For example, a waste allowance of 0% or 25% is valid, and a slab length of exactly 1,000 ft is valid.

Number entry rules:
- Numbers can have decimals (for example 7.5 or 13.5).
- Extra spaces before and after an entry are removed before it is checked.
- The symbols %, $, and commas are not allowed in a box. Type `1000`, not `1,000`; `10`, not `10%`; `165`, not `$165`.
- Every number must be finite. Entries such as `inf`, `nan`, and `1e999` are invalid.

Start time rules:
- Enter the time as h:mm or hh:mm followed by AM or PM, for example `7:00 AM` or `07:00 PM`.
- AM and PM can use any capital letters (`am`, `Am`, `PM`, `pm`), and the space before AM/PM is optional (`7:00am` is valid).
- The hour must be 1 to 12 and the minutes must be 00 to 59.
- 24-hour times (for example `19:00` or `0:30`) are invalid, even when AM/PM is added (`0:30 AM` and `13:00 PM` are invalid).
- 12:00 AM is midnight and 12:00 PM is noon.

When the app opens, the input boxes are already filled with the example values in the table above.

If a box is empty or a number is outside its rule, the app shows a message that says which box is wrong, clears the results, and does not calculate.

## Calculations

### Number Handling

- The public `plan_pour(inputs)` function accepts the nine agreed input keys. Numeric values may be entry-box strings, integers, floats, or `Decimal` values; numeric inputs are converted with `Decimal(str(value).strip())` and validated before calculation. The desktop interface should pass entry-box strings so the decimal text is preserved.
- Volume, money, and duration calculations use `Decimal`; do not convert values to binary floating point for calculation.
- Display rounding uses `Decimal.quantize(..., rounding=ROUND_HALF_UP)`; concrete order quantity is separately rounded up using decimal ceiling to the next 0.5 yd³. Do not use Python's built-in `round()`, because it rounds a value ending in exactly 5 to the nearest even number.
- To keep results exact, multiply before dividing. The formulas below are written in the order they should be calculated.
- `plan_pour` returns unrounded volume, order, interval, and duration values. `results_view.py` formats displayed volumes and quantities to 2 decimal places and intervals and durations to whole minutes using half-up rounding. Cost is rounded to 2 decimal places in the calculation engine.

### Concrete Quantity

- Slab area (ft²) = Slab length (ft) × Slab width (ft).
- Concrete volume (yd³) = Slab length (ft) × Slab width (ft) × Slab thickness (in) / 324. This is the same as Slab area (ft²) × (Slab thickness (in) / 12) / 27, where 324 = 12 in/ft × 27 ft³/yd³.
- Volume with waste (yd³) = Slab length (ft) × Slab width (ft) × Slab thickness (in) × (100 + Waste allowance (%)) / 32,400. This is the same as Concrete volume (yd³) × (1 + Waste allowance (%) / 100).
- Use the unrounded volume with waste for the concrete order. Round the concrete order up to the nearest 0.5 yd³. If the volume with waste is already a multiple of 0.5 yd³, leave it unchanged.
- Display concrete volume, volume with waste, and concrete order quantity rounded to 2 decimal places. Do not use displayed volume values as the input for later calculations.
- Use standard half-up decimal rounding for displayed values and schedule times. This means a value ending in exactly 5 is rounded upward.

### Truckloads

- Number of truckloads = ceiling(Concrete order quantity (yd³) / Truck capacity (yd³)).
- Truck number is a whole number starting at 1.
- Every truck except the final truck carries the full truck capacity.
- Final truck quantity (yd³) = Concrete order quantity (yd³) - Truck capacity (yd³) × (Number of truckloads - 1). If this calculation is 0 yd³ for a full truckload order, the final truck carries the truck capacity.
- A partial load means the final truck carries less than the truck capacity.
- Display every truck quantity rounded to 2 decimal places.

### Truck Arrival Schedule

- Arrival interval (minutes) = Truck capacity (yd³) × 60 / Placement rate (yd³/hr).
- Round the displayed arrival interval to the nearest whole minute using half-up rounding.
- The first truck arrives at the entered start time.
- Truck arrival time = Start time + (Truck number - 1) × Truck capacity (yd³) × 60 / Placement rate (yd³/hr). This uses the unrounded arrival interval.
- Round each displayed arrival time to the nearest whole minute using half-up rounding, then format it in 12-hour h:mm AM/PM time.
- A time after midnight of the start day shows "(+1 day)" after it, for example 12:10 AM (+1 day). A time two or more days later shows the number of days, for example (+2 days).
- Each truck is scheduled to arrive when the previous truck is expected to finish unloading.

### Pour Duration

- Pour duration (minutes) = Concrete order quantity (yd³) × 60 / Placement rate (yd³/hr).
- Completion time = Start time + Unrounded pour duration (minutes).
- Round the displayed pour duration to the nearest whole minute and the completion time to the nearest whole minute using half-up rounding.
- Format the completion time in 12-hour h:mm AM/PM time, with "(+1 day)" when it is after midnight of the start day, the same as the arrival times.
- These calculations assume continuous concrete placement without delays.

### Weather Warnings

- Use the outdoor temperature entered by the user.
- Below 40°F: cold weather warning.
- 40°F to below 90°F: normal weather with no temperature warning.
- 90°F or above: hot weather warning.
- These are simplified planning thresholds, not actual concrete placement safety determinations.

### Cost

- Total concrete cost ($) = Concrete order quantity (yd³) × Concrete price ($/yd³).
- Round the total concrete cost to 2 decimal places using half-up decimal rounding.

### Input Validation

- Slab length (ft), slab width (ft), slab thickness (in), truck capacity (yd³), placement rate (yd³/hr), and concrete price ($/yd³) must be greater than 0 and no more than their maximums in the Inputs table.
- Waste percentage must be from 0% to 25%.
- Air temperature must be from -20°F to 120°F.
- All ranges include their endpoints.
- Every number must be finite. `inf`, `nan`, and similar entries are invalid. Check that a number is finite before checking its range.
- Start time must follow the start time rules in the Inputs section.
- Blank or invalid numerical inputs should produce an error message instead of causing the app to crash.
- The app must identify the invalid input by name, clear all displayed results, and must not calculate.

### calculations.py Functions

`calculations.py` contains calculation and input-checking logic only; it does not import Tkinter. `plan_pour` converts and validates the input values before passing `Decimal` values to the calculation helpers. The schedule uses `datetime` and `timedelta`; display times are rounded to the nearest minute with half-up behavior.

| Function | Inputs | Returns |
| --- | --- | --- |
| `parse_number(text, field_name, minimum, maximum, allow_minimum)` | Numeric text/value, the box label, its range, and whether the minimum itself is allowed | A finite `Decimal`. Raises `InputError` naming the box if blank, invalid, non-finite, or out of range. |
| `parse_start_time(text)` | Start time text | Minutes after midnight as an `int` (0 to 1,439). Raises `InputError` if the time is invalid. |
| `concrete_quantities(length_ft, width_ft, thickness_in, waste_pct)` | Slab size and waste allowance | `area_ft2`, `volume_yd3`, and `volume_with_waste_yd3` as unrounded `Decimal` values, plus `order_yd3` rounded up to 0.5 yd³ |
| `truck_count(order_yd3, capacity_yd3)` | Concrete order and truck capacity | Whole truck count, rounded up |
| `final_truck_quantity(order_yd3, capacity_yd3)` | Concrete order and truck capacity | Final load quantity in yd³; returns the full capacity for an exact full-truck order |
| `truck_loads(order_yd3, capacity_yd3)` | Concrete order and truck capacity | List of `Decimal` truck quantities in yd³ |
| `unloading_duration_minutes(quantity_yd3, rate_yd3_hr)` | A truck's quantity and placement rate | Unrounded unloading duration in minutes |
| `arrival_interval_minutes(capacity_yd3, rate_yd3_hr)` | Truck capacity and placement rate | Unrounded interval in minutes |
| `arrival_schedule(start_time, order_yd3, capacity_yd3, rate_yd3_hr)` | Start time (`datetime`, `time`, or 12-hour string), order, capacity, and rate | List of schedule dictionaries described below; times are formatted with day offsets |
| `pour_duration_minutes(order_yd3, rate_yd3_hr)` | Concrete order and placement rate | Unrounded pour duration in minutes |
| `estimated_completion_time(start_time, order_yd3, rate_yd3_hr)` | Start time, concrete order, and placement rate | Formatted completion time, including a day offset if needed |
| `format_datetime(value, start)` | A `datetime` value and the start `datetime` | 12-hour clock text rounded to the nearest minute, with a day offset when applicable |
| `weather_status(temperature_f)` | Air temperature | `"cold"`, `"normal"`, or `"hot"` |
| `weather_message(temperature_f)` | Air temperature | Planning warning or normal-weather message, including the safety disclaimer |
| `total_cost(order_yd3, price_per_yd3)` | Concrete order and price | Total material cost rounded to 2 decimal places |
| `plan_pour(inputs)` | Dictionary containing the required input keys listed below; numerical values can be strings, integers, floats, or `Decimal`, while `start_time` is a string | Validated result dictionary described below. Raises `InputError` for the first invalid input in input order. |

Required input keys are `length_ft`, `width_ft`, `thickness_in`, `waste_pct`, `truck_capacity_yd3`, `placement_rate_yd3_hr`, `start_time`, `temperature_f`, and `price_per_yd3`.

The public result dictionary preserves the keys consumed by `results_view.py`: `area_ft2`, `volume_yd3`, `volume_with_waste_yd3`, `order_yd3`, `truck_count`, `arrival_interval` (minutes), `pour_duration` (minutes), `completion_time`, `cost` (dollars), `weather_message`, and `schedule`. It also provides `final_truck_quantity_yd3` and `weather_status` (`"cold"`, `"normal"`, or `"hot"`). Area and volume fields use ft² and yd³ as indicated by their names; order, truck quantities, and final truck quantity are in yd³.

Each `schedule` entry is a dictionary with `truck_number` (whole-number sequence starting at 1), `quantity` (yd³), `arrival_time` (formatted clock text), `unloading_duration_minutes` (unrounded `Decimal` minutes), `unloading_completion_time` (formatted clock text), and `partial_load` (boolean). These keys match the columns and partial-load handling in `results_view.py`.

`InputError` is a `ValueError` subclass. It exposes `field_name` and `message`; converting the exception to text yields a user-readable message including the invalid input label.

**Current integration status:** The Calculate button validates the inputs, runs `plan_pour(inputs)`, and displays the calculated results and truck arrival schedule through `results_view.py`.

## Outputs

- Slab area in square feet
- Concrete volume in cubic yards, without waste and with waste (rounded to 2 decimals)
- Concrete order quantity in cubic yards, rounded up to the nearest 0.5 yd³ (shown with 2 decimals)
- Number of trucks, always rounded up, because you cannot order part of a truck
- Minutes between truck arrivals
- A schedule table with the truck number, arrival time, and cubic yards on each truck (the last truck may be a partial load)
- Pour duration in minutes
- The time the pour should be finished
- A weather message: cold weather below 40 °F, hot weather at 90 °F or above, or normal
- Total concrete cost in dollars (rounded to 2 decimals)

## Screens

The app has one clean, professional desktop screen with a simple construction-themed appearance. It uses clear labels, readable text, and separate sections for inputs and results.

The input section lets the contractor enter the slab length in ft, slab width in ft, slab thickness in in, waste allowance in %, truck capacity in yd³, placement rate in yd³/hr, start time in h:mm AM/PM, air temperature in °F, and concrete price in $/yd³. When the app opens, the boxes are filled with the example values from the Inputs table. The user enters or changes values and selects Calculate to run the pour plan.

The Reset button clears all input boxes and all results so the user can start a new calculation. If a field is empty or has a value outside the rules in the Inputs table, the app identifies the invalid box in a message, clears the results, and does not calculate.

When the inputs are valid, the app shows the slab area, concrete volume without waste and with waste, concrete order quantity, number of trucks, minutes between truck arrivals, pour duration, estimated pour finish time, and total concrete cost in $ in a results section. A truck arrival schedule table lists the truck number, arrival time, and cubic yards on each truck. The schedule marks the last truck as a partial load when it carries less than the truck capacity.

The app also displays a clear weather warning: cold weather below 40 °F, hot weather at 90 °F or above, or normal. Users can review the schedule and warnings, correct an input, and select Calculate again.

## Platform and structure

This is a desktop app written in Python with Tkinter. You start it by typing `python app.py` in the terminal. Tkinter comes with Python, so no extra packages are needed.

Files:
- `app.py`: the window, the input boxes, and the Calculate and Reset buttons
- `results_view.py`: the results section and the truck schedule table
- `calculations.py`: all the math (volume, trucks, schedule, weather check, cost) and input checking
- `test_calculations.py`: automated tests (Python's built-in `unittest`) that run every validation case below against `calculations.py`. Run them with `python -m unittest test_calculations`.
- `spec.md`: this design document
- `README.md`: how to install and use the app
- `AGENTS.md` and `CLAUDE.md`: rules for the AI agent
- `prompt-logs/`: one prompt log for each team member


## Out of scope

The app does not handle structural engineering design, live weather tracking, GPS truck tracking, actual concrete ordering, or complex slab shapes. It provides planning calculations and does not replace engineering review or decisions made by qualified professionals.

The schedule and cost also leave out:
- Any delay between trucks (for example, time to swap trucks or wash out).
- Supplier minimum loads and short-load fees.
- Taxes and delivery charges.

## Validation plan

### Test 1: Standard Concrete Pour

Inputs:
- Length: 40 ft
- Width: 60 ft
- Thickness: 6 in
- Waste: 5%
- Truck capacity: 10 yd³
- Placement rate: 30 yd³/hr
- Start time: 7:00 AM
- Temperature: 65°F
- Concrete price: $165/yd³

Hand calculations:
- Area = 40 ft × 60 ft = 2,400 ft²
- Raw volume = 2,400 ft² × (6 in / 12) / 27 = 44.44 yd³
- Volume with waste = 44.4444 yd³ × 1.05 = 46.67 yd³
- Rounded order = 47.00 yd³
- Truckloads = 47.00 yd³ / 10 yd³, rounded up = 5
- Arrival interval = 10 yd³ / 30 yd³/hr × 60 = 20 minutes
- Pour duration = 47.00 yd³ / 30 yd³/hr × 60 = 94 minutes
- Total cost = 47.00 yd³ × $165/yd³ = $7,755.00

Expected results:
- Slab area: 2,400 ft²
- Concrete volume: 44.44 yd³
- Volume with waste: 46.67 yd³
- Concrete order: 47.00 yd³
- Truckloads: 5
- Truck quantities: 10.00 yd³, 10.00 yd³, 10.00 yd³, 10.00 yd³, and 7.00 yd³ (partial load)
- Arrival times: 7:00 AM, 7:20 AM, 7:40 AM, 8:00 AM, and 8:20 AM
- Pour duration: 94 minutes
- Completion time: 8:34 AM
- Weather: normal weather with no temperature warning
- Total cost: $7,755.00

Verification:
Enter the inputs into the app and compare every result to the hand calculations.

### Test 2: Small Pour

Inputs:
- Length: 20 ft
- Width: 20 ft
- Thickness: 4 in
- Waste: 0%
- Truck capacity: 10 yd³
- Placement rate: 30 yd³/hr
- Start time: 7:00 AM
- Temperature: 65°F
- Concrete price: $165/yd³

Expected results:
- Area: 400 ft²
- Raw volume: 4.94 yd³
- Volume with waste: 4.94 yd³
- Rounded order: 5.00 yd³
- Truckloads: 1
- Final truck quantity: 5.00 yd³
- Arrival interval: 20 minutes
- Schedule: Truck 1, 7:00 AM, 5.00 yd³, marked as a partial load
- Pour duration: 10 minutes
- Completion time: 7:10 AM
- Weather: normal weather with no temperature warning
- Total cost: $825.00

Verification:
Enter the inputs and confirm that the application correctly handles a partially filled truck.

### Test 3: Weather Warnings

Inputs for each temperature:
- Length: 20 ft
- Width: 20 ft
- Thickness: 4 in
- Waste: 0%
- Truck capacity: 10 yd³
- Placement rate: 30 yd³/hr
- Start time: 7:00 AM
- Concrete price: $165/yd³

Test temperatures individually: -20°F, 30°F, 39°F, 40°F, 65°F, 89°F, 90°F, 100°F, and 120°F.

Expected:
- -20°F, 30°F, and 39°F produce a cold weather warning.
- 40°F, 65°F, and 89°F produce normal weather with no temperature warning.
- 90°F, 100°F, and 120°F produce a hot weather warning.
- Temperatures outside -20°F to 120°F are rejected as invalid inputs rather than producing a weather warning.

Verification:
Change the temperature and check the displayed warning.

### Test 4: Invalid Inputs

Use valid inputs for a baseline pour, then change one field at a time:
- Length: 0 ft, -1 ft, and 1000.1 ft
- Width: 0 ft, -1 ft, and 1000.1 ft
- Thickness: 0 in, -1 in, and 48.1 in
- Waste: -1% and 26%
- Truck capacity: 0 yd³, -1 yd³, and 15.1 yd³
- Placement rate: 0 yd³/hr, -1 yd³/hr, and 200.1 yd³/hr
- Temperature: -21°F and 121°F
- Concrete price: $0/yd³, -$1/yd³, and $1000.01/yd³ (typed as `0`, `-1`, and `1000.01`)
- Start time: 25:00 AM, 7:60 AM, missing AM/PM (`7:00`), and a 24-hour time (`19:00`)
- Blank length, width, thickness, waste, truck capacity, placement rate, temperature, start time, and concrete price fields
- Letters in each numerical field
- `inf`, `nan`, and `1e999` in each numerical field
- Symbols that are not allowed: `10%` for waste, `$165` for concrete price, and `1,000` for length

Expected:
- The application identifies the invalid field by name.
- The application displays an error message and does not calculate or crash.
- Any results already on the screen are cleared.
- `1e999` is rejected because it is above the field's maximum (or outside the temperature and waste ranges).

Verification:
Enter each invalid value individually and observe the application response. Repeat for blank and nonnumeric input.

### Test 5: Calculation Consistency

Inputs for the first pour:
- Length: 20 ft
- Width: 20 ft
- Thickness: 4 in
- Waste: 10%
- Truck capacity: 10 yd³
- Placement rate: 30 yd³/hr
- Start time: 7:00 AM
- Temperature: 65°F
- Concrete price: $165/yd³

Change only slab length to 40 ft.

Expected for the first pour (20 ft):
- Area: 400 ft²
- Concrete volume: 4.94 yd³
- Volume with waste: 5.43 yd³
- Concrete order: 5.50 yd³
- Truckloads: 1 (5.50 yd³, partial load, arriving at 7:00 AM)
- Pour duration: 11 minutes
- Completion time: 7:11 AM
- Total cost: $907.50

Expected for the updated pour (40 ft):
- Area: 800 ft²
- Concrete volume: 9.88 yd³
- Volume with waste: 10.86 yd³
- Concrete order: 11.00 yd³
- Truckloads: 2 (10.00 yd³ at 7:00 AM, and 1.00 yd³ partial load at 7:20 AM)
- Pour duration: 22 minutes
- Completion time: 7:22 AM
- Total cost: $1,815.00

Expected comparison:
- The first unrounded concrete volume and the updated unrounded concrete volume have a 1:2 ratio.

Verification:
Compare the original and updated calculations.

### Test 6: Full Truckload Order and Overnight Schedule

Inputs:
- Length: 30 ft
- Width: 54 ft
- Thickness: 6 in
- Waste: 0%
- Truck capacity: 10 yd³
- Placement rate: 30 yd³/hr
- Start time: 11:30 PM
- Temperature: 65°F
- Concrete price: $165/yd³

Expected:
- Concrete order: 30.00 yd³
- Truckloads: 3
- Each truck carries 10.00 yd³, and no truck is marked as a partial load
- Arrival times: 11:30 PM, 11:50 PM, and 12:10 AM (+1 day)
- Completion time: 12:30 AM (+1 day)
- Weather: normal weather with no temperature warning
- Total cost: $4,950.00

Verification:
Confirm that no unnecessary fourth truck is scheduled and that the times correctly cross midnight.

### Test 7: Waste and 0.5 yd³ Order Rounding

Test each case with:
- Width: 10 ft
- Truck capacity: 10 yd³
- Placement rate: 30 yd³/hr
- Start time: 7:00 AM
- Temperature: 65°F
- Concrete price: $165/yd³

Cases:
- Length: 13.5 ft and thickness: 4 in, with 0% waste
- Length: 13.5 ft and thickness: 4 in, with 25% waste
- Length: 13.5 ft and thickness: 8 in, with 5% waste

Hand calculation for the first case:
- Area = 135 ft²
- Raw volume = 135 × (4 / 12) / 27 = 1.6667 yd³
- Volume with waste = 1.6667 yd³
- Rounded order = 2.00 yd³

Hand calculation for the 25% waste case:
- Area = 135 ft²
- Raw volume = 1.6667 yd³
- Volume with waste = 2.0833 yd³
- Rounded order = 2.50 yd³

Hand calculation for the 8 in, 5% waste case:
- Area = 135 ft²
- Raw volume = 135 × (8 / 12) / 27 = 3.3333 yd³
- Volume with waste = 13.5 × 10 × 8 × 105 / 32,400 = 3.50 yd³ exactly
- Rounded order = 3.50 yd³

Expected:
- The first case orders 2.00 yd³.
- The 25% case orders 2.50 yd³.
- The 8 in, 5% waste case orders 3.50 yd³, not 4.00 yd³. Floating-point math gives 3.5000000000000004 yd³ here and would wrongly round up, so this case checks that the app uses `Decimal`.
- A value exactly on a 0.5 yd³ boundary is unchanged.

Verification:
Enter all three cases and confirm that rounding starts from the unrounded volume with waste and then rounds upward to 0.5 yd³.

### Test 8: Truck Capacity and Partial Load

Inputs:
- Length: 9 ft
- Width: 9 ft
- Thickness: 4 in
- Waste: 0%
- Truck capacity: 6 yd³
- Placement rate: 30 yd³/hr
- Start time: 8:00 AM
- Temperature: 65°F
- Concrete price: $165/yd³

Expected:
- Raw volume = 1.00 yd³
- Rounded order = 1.00 yd³
- Truckloads = 1
- Final truck quantity = 1.00 yd³, marked as a partial load
- No truck is scheduled to carry more than 6.00 yd³

Verification:
Confirm that one truck is scheduled and that the truck quantity is the full ordered quantity rather than the full truck capacity.

### Test 9: Fractional Schedule Times

Inputs:
- Length: 20 ft
- Width: 20 ft
- Thickness: 4 in
- Waste: 0%
- Truck capacity: 7 yd³
- Placement rate: 24 yd³/hr
- Start time: 11:50 AM
- Temperature: 65°F
- Concrete price: $165/yd³

Expected:
- Raw volume = 4.94 yd³ (unrounded 4.938...)
- Rounded order = 5.00 yd³
- Truckloads = 1
- Arrival interval = 17.5 minutes, displayed as 18 minutes
- Pour duration = 12.5 minutes, displayed as 13 minutes
- Arrival time = 11:50 AM
- Completion time = 12:03 PM

Verification:
Confirm half-up rounding and verify that a fractional duration is displayed in whole clock minutes.

### Test 10: Cost and Result Rounding

Inputs:
- Length: 27 ft
- Width: 10 ft
- Thickness: 6 in
- Waste: 0%
- Truck capacity: 10 yd³
- Placement rate: 30 yd³/hr
- Start time: 7:00 AM
- Temperature: 65°F
- Concrete price: $10.005/yd³

Expected:
- Raw volume = 5.00 yd³
- Rounded order = 5.00 yd³
- Truckloads = 1
- Total cost = $50.03

Verification:
Confirm that the total cost is rounded half-up to 2 decimal places.

### Test 11: Start Time Formats

Use the Test 2 inputs (one truck, 10-minute pour) and change only the start time.

Expected for valid times:
- `12:00 AM` (midnight): arrival 12:00 AM, completion 12:10 AM
- `12:00 PM` (noon): arrival 12:00 PM, completion 12:10 PM
- `12:30 AM`: arrival 12:30 AM, completion 12:40 AM
- `7:00am`, `07:00 AM`, and `7:00 Am`: accepted, arrival 7:00 AM

Expected for invalid times:
- `0:30 AM` is rejected because the hour must be 1 to 12.
- `13:00 PM` is rejected because the hour must be 1 to 12.
- The app names the start time box, clears the results, and does not calculate.

Verification:
Enter each start time and compare the arrival and completion times, or the error message.

### Calculation Engine Validation Results (2026-12-05)

These validation cases were run through the real `plan_pour(inputs)` function and calculation helpers. The complete `python -m unittest test_calculations` suite passed (44 tests). UI-only behavior such as clearing Tkinter widgets is not covered by this calculation-engine validation.

| Test | Inputs | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- |
| Standard pour | 40 ft × 60 ft slab; 6 in thickness; 5% waste; 10 yd³ truck; 30 yd³/hr rate; 7:00 AM; 65°F; $165/yd³ | Area 2,400 ft²; raw 44.444444 yd³; with waste 46.666667 yd³; order 47 yd³; 5 loads (10, 10, 10, 10, 7 yd³); arrivals 7:00, 7:20, 7:40, 8:00, 8:20 AM; duration 94 min; completion 8:34 AM; cost $7,755.00 | Area 2,400 ft²; raw 44.444444 yd³; with waste 46.666667 yd³; order 47 yd³; 5 loads (10, 10, 10, 10, 7 yd³); arrivals 7:00, 7:20, 7:40, 8:00, 8:20 AM; duration 94 min; completion 8:34 AM; cost $7,755.00 | PASS |
| Small partial load | 20 ft × 20 ft; 4 in; 0% waste; 10 yd³ truck; 30 yd³/hr; 7:00 AM; 65°F; $165/yd³ | 5 yd³ order; one partial load; 10 min duration; 7:10 AM completion | 5 yd³ order; one 5 yd³ partial load; 10 min duration; 7:10 AM completion | PASS |
| Exact full truckloads | 30 ft × 54 ft; 6 in; 0% waste; 10 yd³ truck; 30 yd³/hr; 7:00 AM; 65°F; $165/yd³ | 30 yd³ order; 3 full loads of 10 yd³; no partial loads | 30 yd³ order; 3 full loads of 10 yd³; no partial loads | PASS |
| Zero waste | 13.5 ft × 10 ft; 4 in; 0% waste; 10 yd³ truck; 30 yd³/hr; 7:00 AM; 65°F; $165/yd³ | Raw and waste volume 1.666667 yd³; order 2 yd³ | Raw and waste volume 1.666667 yd³; order 2 yd³ | PASS |
| Waste/order rounding boundaries | 13.5 ft × 10 ft; 4 in/0% waste, 4 in/25% waste, and 8 in/5% waste; 10 yd³ truck; 30 yd³/hr | Orders 2 yd³, 2.5 yd³, and exactly 3.5 yd³ | Orders 2.0 yd³, 2.5 yd³, and 3.5 yd³ | PASS |
| Partial final load | Standard pour inputs | Final truck carries 7 yd³ and is marked partial | Final truck carries 7 yd³ and is marked partial | PASS |
| Truck capacity partial-load case | 9 ft × 9 ft; 4 in; 0% waste; 6 yd³ truck; 30 yd³/hr; 8:00 AM; 65°F; $165/yd³ | 1 yd³ order on one partial truck, not exceeding 6 yd³ capacity | 1.0 yd³ order and one 1.0 yd³ partial truck | PASS |
| Overnight schedule | 30 ft × 54 ft; 6 in; 0% waste; 10 yd³ truck; 30 yd³/hr; 11:30 PM; 65°F; $165/yd³ | Arrivals 11:30 PM, 11:50 PM, 12:10 AM (+1 day); completion 12:30 AM (+1 day) | Arrivals 11:30 PM, 11:50 PM, 12:10 AM (+1 day); completion 12:30 AM (+1 day) | PASS |
| Hot weather | Standard pour inputs; 90°F | Hot status and hot-weather warning | `hot`; hot-weather placement and curing warning | PASS |
| Cold weather | Standard pour inputs; 30°F | Cold status and cold-weather warning | `cold`; cold-weather placement and curing warning | PASS |
| Temperature boundaries | Standard pour inputs at -20°F, 30°F, 39°F, 40°F, 65°F, 89°F, 90°F, 100°F, and 120°F | Cold below 40°F; normal from 40°F to below 90°F; hot at or above 90°F | `cold`, `cold`, `cold`, `normal`, `normal`, `normal`, `hot`, `hot`, `hot` | PASS |
| Material cost | 27 ft × 10 ft; 6 in; 0% waste; $10.005/yd³ | 5 yd³ order; $50.03 total cost | 5 yd³ order; $50.03 total cost | PASS |
| Fractional schedule rounding | 20 ft × 20 ft; 4 in; 0% waste; 7 yd³ truck; 24 yd³/hr; 11:50 AM; 65°F; $165/yd³ | 17.5 min interval (display 18 min); 12.5 min pour (display 13 min); completion 12:03 PM | Interval 17.5 min; pour duration 12.5 min; completion 12:03 PM | PASS |
| Valid start-time formats | One-truck 5 yd³ pour; start times 12:00 AM, 12:00 PM, 12:30 AM, 7:00am, 07:00 AM, and 7:00 Am | All accepted; arrivals and completion times correctly formatted | All six formats accepted and expected arrival/completion times matched | PASS |
| Invalid input rejection | One field at a time: missing/blank, invalid text/symbols, NaN/infinity/1e999, out-of-range values, or invalid start time | Raise a field-specific `InputError`; do not calculate | All tested invalid values raised `InputError` identifying the corresponding input | PASS |
| Doubling length | 20 ft then 40 ft length; 20 ft width; 4 in; 10% waste; other inputs unchanged | Doubling length doubles the unrounded volume | 4.938271604938271604938271605 yd³ then 9.876543209876543209876543210 yd³; ratio 2 | PASS |
| Truck quantity sum | Standard pour inputs | Sum of all truck quantities equals the 47 yd³ order | 47 yd³ total truck quantity equals 47 yd³ order | PASS |
| Final-truck completion | Standard pour inputs | Final truck completion equals overall completion at 8:34 AM | Final truck and overall completion both 8:34 AM | PASS |
| Current application defaults | 40 ft × 30 ft; 4 in; 10% waste; 10 yd³ truck; 30 yd³/hr; 7:00 AM; 75°F; $165/yd³ | Area 1,200 ft²; raw 14.814815 yd³; with waste 16.296296 yd³; order 16.5 yd³; 2 loads (10 and 6.5 yd³); 20 min interval; arrivals 7:00 and 7:20 AM; duration 33 min; completion 7:33 AM; cost $2,722.50; normal weather | All expected values matched; weather status `normal` and message begins “No temperature warning.” | PASS |

### Validation Rerun (2026-12-08)

Ran `python -m unittest test_calculations`: all 44 tests passed. The test results below map that run to the 11 validation cases above. The cost display formatter was also checked with `$2,722.50` and `$50.03`; Jordan reports manually confirming the corrected `$2,722.50` display in the app.

| Test | Actual result | Status |
| --- | --- | --- |
| 1: Standard Concrete Pour | Standard inputs and calculated outputs passed in the calculation suite. | PASS |
| 2: Small Pour | The 5 yd³ order and one partial truck passed. | PASS |
| 3: Weather Warnings | Cold, normal, hot, and threshold temperatures passed. | PASS |
| 4: Invalid Inputs | Invalid and non-finite values were rejected with field-specific errors. | PASS |
| 5: Calculation Consistency | Doubling slab length doubled the unrounded volume. | PASS |
| 6: Full Truckload Order and Overnight Schedule | Exact full loads and the overnight arrival/completion times passed. | PASS |
| 7: Waste and 0.5 yd³ Order Rounding | Waste cases and exact 0.5 yd³ boundaries passed. | PASS |
| 8: Truck Capacity and Partial Load | The partial truck stayed within capacity. | PASS |
| 9: Fractional Schedule Times | Fractional durations and displayed clock times passed. | PASS |
| 10: Cost and Result Rounding | Half-up cost rounding passed; the view formatter produced `$2,722.50` and `$50.03`. | PASS |
| 11: Start Time Formats | Valid formats were accepted and invalid formats rejected. | PASS |

### Manual UI Validation (2026-12-08)

The following results were manually performed by the user. They are separate from the automated calculation test results above.

| Manual test | Actual result | Status |
| --- | --- | --- |
| Default calculation and truck schedule | Default results and truck schedule displayed correctly. | PASS |
| Cost formatting | Total cost displayed as `$2,722.50`. | PASS |
| Reset behavior | Reset cleared inputs, results, schedule, and warnings. | PASS |
| Blank inputs | Blank inputs displayed an error. | PASS |
| Repeated calculation update | Changing slab length from 40 ft to 80 ft updated results correctly without duplicate schedule rows. | PASS |
| Normal weather color | 75°F displayed green. | PASS |
| Cold weather color | 30°F displayed blue. | PASS |
| Hot weather color | 100°F displayed red. | PASS |
| Negative slab length | Negative length displayed an error, cleared previous results, and focused the invalid field. | PASS |

Manual verification remains for UI scenarios not listed above: the small-pour display, overnight and fractional-time schedules, waste/order rounding boundaries, the 6 yd³ truck-capacity case, additional weather threshold temperatures, valid start-time variants, and invalid-input variants beyond blank and negative length. Their calculation logic is covered by the automated suite; the Tkinter interactions and displays are not.

## Team workflow

| Person | Responsible for |
| --- | --- |
| Sandy | Repository setup, spec sections (Purpose, Users, Inputs, Outputs, Platform), `app.py` (window and input screen), README |
| Luke | Spec sections (Calculations, Validation plan), `calculations.py`, `test_calculations.py`, running the validation tests |
| Jordan | Spec sections (Screens, Out of scope), `results_view.py` (results screen and schedule table) |

- Everyone pulls before starting work and pushes after each change that passes validation.
- Each person commits from their own GitHub account.
- We split the work by file so two people do not edit the same file at the same time.
- We use our group chat to say when we start and finish a task.
