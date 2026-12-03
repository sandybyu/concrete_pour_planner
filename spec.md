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