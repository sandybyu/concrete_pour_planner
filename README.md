# Concrete Pour Planner

## What the app does

The Concrete Pour Planner helps contractors plan a concrete slab pour.
It is for small contractors, site superintendents, and construction management students.

You type in the slab size and a few job details.
The app then tells you:

- The slab area (ft²).
- The concrete volume, without waste and with waste (yd³).
- How much concrete to order, rounded up to the nearest 0.5 yd³.
- How many trucks you need.
- When each truck should arrive, and how much concrete each truck carries.
- How long the pour will take (minutes) and when it will finish.
- The total concrete cost ($).
- A weather warning if it is below 40 °F or at 90 °F or above.

The app does the unit changes and truck scheduling for you, so you do not have to do them by hand.

## How to use it

1. Start the app. The input boxes open with example values.
2. Enter your slab length (ft), width (ft), and thickness (in).
3. Enter the waste allowance (%), truck capacity (yd³), and placement rate (yd³/hr).
4. Enter the start time (for example `7:00 AM`), the air temperature (°F), and the concrete price ($/yd³).
5. Click **Calculate**.

![Input screen](screenshots/input_screen.png)

The results show the pour summary, the truck arrival schedule, and the weather message.
If the last truck carries less than a full load, the schedule marks it as a partial load.

![Results screen](screenshots/results_screen.png)

If a box is empty or has a bad value, the app shows a message that names the box.
It clears the results and does not calculate.

Click **Reset** to clear all boxes and results.

Type numbers only. Do not type `%`, `$`, or commas. For example, type `1000`, not `1,000`.

## How to run it

You need Python 3. We tested the app with Python 3.15.

Tkinter comes with Python, so you do not need to install any other packages.

Open a terminal in the project folder and run:

```
python app.py
```

To run the tests, use Python's built-in `unittest`:

```
python -m unittest
```

The tests check the calculations against the validation cases in [spec.md](spec.md).

## Files

- `app.py`: the window, the input boxes, and the Calculate and Reset buttons.
- `results_view.py`: the results section, the truck schedule table, and the weather message.
- `calculations.py`: all the math and input checking.
- `test_calculations.py`: the automated tests.
- `spec.md`: the design document.
- `prompt-logs/`: one AI prompt log for each team member.

## Team contributions

### Sandy (sandybyu)

- Set up the Git repository and the GitHub repository. Added `AGENTS.md` and `CLAUDE.md`.
- Wrote the `spec.md` outline and the Purpose, Users, Inputs, Outputs, Platform and structure, and Team workflow sections.
- Reviewed the whole spec design and applied 18 fixes. These included exact decimal math, input maximums, start time rules, the "(+1 day)" time display, and new test cases.
- Wrote `app.py`: the window, the 9 input boxes, and the Calculate and Reset buttons.
- Added the construction look to `app.py`: gray background, yellow header, and yellow and dark buttons.
- Connected `app.py` to `calculations.py` and `results_view.py`. Calculate now shows results or an error message. Reset clears the boxes and the results.
- Added the input screen and results screen screenshots.
- Wrote this README.
- Project coordination:
  - Chose the project idea, added Luke's suggestions (placement rate and cost), and got TA approval.
  - Asked teammates to choose their parts first, then suggested changes so the work would be more balanced between Luke and Jordan.
  - Invited teammates to the repository and helped them get access.
  - Ran the agent design review and submitted the design (Part 1) in Learning Suite.
  - Signed the team up for the presentation and kept the team on schedule in our group chat.


### Luke (lukelavalliere)

- Wrote the Calculations and Validation plan sections of `spec.md`, then reviewed and improved them.
- Built `calculations.py`:
  - Concrete area, volume, order quantity, and cost.
  - Truck count, truck loads, and the truck arrival schedule, including schedules that go past midnight.
  - Pour duration and completion time.
  - Weather warnings and input checking with clear error messages.
  - The `plan_pour(inputs)` function that the app calls.
- Wrote `test_calculations.py`. The full suite has 44 tests, and all of them pass.
- Recorded the validation results in `spec.md` and updated the spec to match the code.

### Jordan (orozco883)

- Wrote the Screens and Out of scope sections of `spec.md`.
- Built `results_view.py`:
  - The pour summary with 9 results and their units.
  - The truck arrival schedule table, with a partial-load mark and a scrollbar.
  - The weather message in blue (cold), green (normal), or red (hot).
- Tested each part of `results_view.py` with sample results and recorded PASS or FAIL in the prompt log.
- Checked the team's progress and whether the full app was ready to run.

## Resources

- GitHub repository: <https://github.com/sandybyu/concrete_pour_planner>
- Python Tkinter documentation: <https://docs.python.org/3/library/tkinter.html>
- Python `decimal` documentation: <https://docs.python.org/3/library/decimal.html>
- Python `datetime` documentation: <https://docs.python.org/3/library/datetime.html>
- Python `unittest` documentation: <https://docs.python.org/3/library/unittest.html>
- AI tools: we used Claude to help write the spec and the code. Each team member's prompts are in `prompt-logs/`.
