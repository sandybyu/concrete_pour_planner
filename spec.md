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
| Slab length | ft | 40 | more than 0 |
| Slab width | ft | 30 | more than 0 |
| Slab thickness | in | 4 | more than 0 |
| Waste allowance | % | 10 | 0 to 25 |
| Truck capacity | yd3 | 10 | more than 0 |
| Placement rate | yd3/hr | 30 | more than 0 |
| Start time | hh:mm AM/PM | 7:00 AM | a valid time |
| Air temperature | °F | 75 | -20 to 120 |
| Concrete price | $/yd3 | 165 | more than 0 |

If a box is empty or a number is outside its rule, the app shows a message that says which box is wrong, and it does not calculate.

## Calculations

### Concrete Quantity

- Slab area (ft²) = Length (ft) × Width (ft)
- Thickness (ft) = Thickness (in) / 12
- Concrete volume (yd³) = Slab area (ft²) × Thickness (ft) / 27
- Volume with waste (yd³) = Concrete volume (yd³) × (1 + Waste percentage / 100)
- Round the concrete order up to the nearest 0.5 yd³. If the quantity is already a multiple of 0.5 yd³, leave it unchanged.

### Truckloads

- Number of truckloads = Concrete order quantity (yd³) / Truck capacity (yd³)
- Round the number of truckloads up to the nearest whole number.
- All trucks carry their maximum capacity except the final truck, which carries the remaining concrete.
- Final truck quantity (yd³) = Concrete order quantity (yd³) - Truck capacity (yd³) × (Number of truckloads - 1)

### Truck Arrival Schedule

- Arrival interval (minutes) = Truck capacity (yd³) / Placement rate (yd³/hr) × 60
- Each truck is scheduled to arrive when the previous truck is expected to finish unloading.
- Truck arrival time = First arrival time + (Truck number - 1) × Arrival interval (minutes)

### Pour Duration

- Pour duration (minutes) = Concrete order quantity (yd³) / Placement rate (yd³/hr) × 60
- Completion time = First truck arrival time + Pour duration (minutes)
- These calculations assume continuous concrete placement without delays.

### Weather Warnings

- Use the outdoor temperature entered by the user.
- Below 40°F: cold weather warning.
- 40°F to below 90°F: no temperature warning.
- 90°F or above: hot weather warning.
- These are simplified planning thresholds, not actual concrete placement safety determinations.

### Cost

- Total concrete cost ($) = Concrete order quantity (yd³) × Concrete price ($/yd³)
- Round the total concrete cost to 2 decimal places.

### Input Validation

- Slab length and width, slab thickness, truck capacity, placement rate, and concrete price must be greater than 0.
- Waste percentage must be from 0% to 25%.
- Air temperature must be from -20°F to 120°F.
- Start time must be a valid hh:mm AM/PM time.
- Blank or invalid numerical inputs should produce an error message instead of causing the app to crash.

## Outputs

- Concrete volume in cubic yards, without waste and with waste (rounded to 2 decimals)
- Number of trucks, always rounded up, because you cannot order part of a truck
- Minutes between truck arrivals
- A schedule table with the truck number, arrival time, and cubic yards on each truck (the last truck may be only partly full)
- The time the pour should be finished
- A weather message: cold weather below 40 °F, hot weather above 90 °F, or normal
- Total concrete cost in dollars (rounded to 2 decimals)

## Screens

The app has one clean, professional desktop screen with a simple construction-themed appearance. It uses clear labels, readable text, and separate sections for inputs and results.

The input section lets the contractor enter the slab length in ft, slab width in ft, slab thickness in in, waste allowance in %, truck capacity in yd3, placement rate in yd3/hr, start time in hh:mm AM/PM, air temperature in °F, and concrete price in $/yd3. The user enters all values and selects Calculate to run the pour plan.

The Reset button clears the input fields and results so the user can start a new calculation. If a field is empty or has a value outside the rules in the Inputs table, the app identifies the invalid box in a message and does not calculate or update the results.

When the inputs are valid, the app shows the concrete volume without waste and with waste, number of trucks, minutes between truck arrivals, estimated pour finish time, and total concrete cost in $ in a results section. A truck arrival schedule table lists the truck number, arrival time, and cubic yards on each truck. The schedule marks the last truck as a partial load when needed.

The app also displays a clear weather warning: cold weather below 40 °F, hot weather above 90 °F, or normal. Users can review the schedule and warnings, correct an input, and select Calculate again.

## Platform and structure

This is a desktop app written in Python with Tkinter. You start it by typing `python app.py` in the terminal. Tkinter comes with Python, so no extra packages are needed.

Files:
- `app.py`: the window, the input boxes, and the Calculate and Reset buttons
- `calculations.py`: all the math (volume, trucks, schedule, weather check, cost)
- `spec.md`: this design document
- `README.md`: how to install and use the app
- `AGENTS.md` and `CLAUDE.md`: rules for the AI agent
- `prompt-logs/`: one prompt log for each team member


## Out of scope

The app does not handle structural engineering design, live weather tracking, GPS truck tracking, actual concrete ordering, or complex slab shapes. It provides planning calculations and does not replace engineering review or decisions made by qualified professionals.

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

Hand calculations:
- Area = 40 ft × 60 ft = 2,400 ft²
- Volume = 2,400 ft² × (6 in / 12) / 27 = 44.44 yd³
- Volume with waste = 46.67 yd³
- Rounded order = 47 yd³
- Truckloads = 47 yd³ / 10 yd³, rounded up = 5
- Arrival interval = 10 yd³ / 30 yd³/hr × 60 = 20 minutes
- Pour duration = 47 yd³ / 30 yd³/hr × 60 = 94 minutes

Expected results:
- Concrete order: 47 yd³
- Truckloads: 5
- Truck quantities: 10 yd³, 10 yd³, 10 yd³, 10 yd³, and 7 yd³
- Arrival times: 7:00 AM, 7:20 AM, 7:40 AM, 8:00 AM, and 8:20 AM
- Completion time: 8:34 AM
- No temperature warning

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

Expected results:
- Area: 400 ft²
- Raw volume: 4.94 yd³
- Rounded order: 5 yd³
- Truckloads: 1
- Final truck quantity: 5 yd³
- Pour duration: 10 minutes
- Completion time: 7:10 AM

Verification:
Enter the inputs and confirm that the application correctly handles a partially filled truck.

### Test 3: Weather Warnings

Test temperatures of 30°F, 39°F, 40°F, 65°F, 89°F, 90°F, and 100°F.

Expected:
- Below 40°F produces a cold weather warning.
- 40°F to below 90°F produces no temperature warning.
- 90°F and above produces a hot weather warning.

Verification:
Change the temperature and check the displayed warning.

### Test 4: Invalid Inputs

Test negative dimensions, zero thickness, zero truck capacity, zero placement rate, negative waste, waste above 25%, temperatures outside -20°F to 120°F, invalid start times, zero or negative concrete price, blank fields, and letters in numerical fields.

Expected:
- The application displays an error message and does not calculate or crash.

Verification:
Enter each invalid value individually and observe the application response.

### Test 5: Calculation Consistency

Double the slab length while keeping all other inputs unchanged.

Expected:
- The slab area and unrounded concrete volume both double.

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

Expected:
- Concrete order: 30 yd³
- Truckloads: 3
- Each truck carries 10 yd³
- Arrival times: 11:30 PM, 11:50 PM, and 12:10 AM the following day
- Completion time: 12:30 AM the following day

Verification:
Confirm that no unnecessary fourth truck is scheduled and that the times correctly cross midnight.

All tests will be recorded as PASS or FAIL after the application is built. Failed tests will be corrected and repeated.

## Team workflow

| Person | Responsible for |
| --- | --- |
| Sandy | Repository setup, spec sections (Purpose, Users, Inputs, Outputs, Platform), input screen, README |
| Luke | Spec sections (Calculations, Validation plan), calculations.py, running the validation tests |
| Jordan | Spec sections (Screens, Out of scope), results screen and schedule table |

- Everyone pulls before starting work and pushes after each change that passes validation.
- Each person commits from their own GitHub account.
- We split the work by file so two people do not edit the same file at the same time.
- We use our group chat to say when we start and finish a task.