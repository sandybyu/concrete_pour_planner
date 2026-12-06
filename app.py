# app.py - Concrete Pour Planner
# Sandy's part: the window, the input boxes, and the Calculate and Reset buttons.

import tkinter as tk
from tkinter import messagebox

from calculations import InputError, plan_pour   # Luke's calculation engine
import results_view                               # Jordan's results section

# colors for a simple construction look
CONCRETE_GRAY = "#d9d9d6"   # window background
CHARCOAL = "#2f2f2f"        # text color
SAFETY_YELLOW = "#f2b705"   # header and Calculate button
WHITE = "#ffffff"           # input boxes


# fonts
TITLE_FONT = ("Segoe UI", 18, "bold")
SECTION_FONT = ("Segoe UI", 12, "bold")
TEXT_FONT = ("Segoe UI", 11)


# Each input: (key plan_pour expects, label the user sees, example value from spec.md)
INPUTS = [
    ("length_ft", "Slab length (ft)", "40"),
    ("width_ft", "Slab width (ft)", "30"),
    ("thickness_in", "Slab thickness (in)", "4"),
    ("waste_pct", "Waste allowance (%)", "10"),
    ("truck_capacity_yd3", "Truck capacity (yd³)", "10"),
    ("placement_rate_yd3_hr", "Placement rate (yd³/hr)", "30"),
    ("start_time", "Start time (h:mm AM/PM)", "7:00 AM"),
    ("temperature_f", "Air temperature (°F)", "75"),
    ("price_per_yd3", "Concrete price ($/yd³)", "165"),
]


def reset():
    """Clear every input box and every result."""
    for box in boxes.values():
        box.delete(0, tk.END)
    results_view.clear_results()


def calculate():
    """Read the 9 boxes, check them, run the math, and show the results."""
    # 1. Read the text in each box. plan_pour gets the text itself so the
    #    decimals stay exact; it trims extra spaces before checking.
    inputs = {key: boxes[label].get() for key, label, _example in INPUTS}

    # 2-3. plan_pour checks every input in order (spec.md, Input Validation)
    #      and only calculates when all of them are OK.
    try:
        results = plan_pour(inputs)
    except InputError as error:
        # Wrong input: clear old results, name the box, and don't calculate.
        results_view.clear_results()
        messagebox.showerror(
            "Invalid input",
            f"Please fix the \"{error.field_name}\" box.\n\n{error.message}",
        )
        bad_box = boxes.get(error.field_name)
        if bad_box is not None:
            bad_box.focus_set()
            bad_box.select_range(0, tk.END)
        return
    except Exception as error:  # safety net so the app never crashes
        results_view.clear_results()
        messagebox.showerror("Calculation error",
                             f"Something went wrong while calculating:\n\n{error}")
        return

    # 4. Show the results in Jordan's results section.
    results_view.show_results(results)


# 1. Make the main window with a gray background
window = tk.Tk()
window.title("Concrete Pour Planner")
window.configure(bg=CONCRETE_GRAY)

# Yellow header bar across the top
header = tk.Label(window, text="Concrete Pour Planner", font=TITLE_FONT,
                  bg=SAFETY_YELLOW, fg=CHARCOAL, pady=10)
header.grid(row=0, column=0, columnspan=2, sticky="ew")

# 2. Input section on the left
input_frame = tk.LabelFrame(window, text="Inputs", font=SECTION_FONT,
                            bg=CONCRETE_GRAY, fg=CHARCOAL, padx=10, pady=10)
input_frame.grid(row=1, column=0, padx=10, pady=10, sticky="n")

boxes = {}
for row, (_key, label_text, example) in enumerate(INPUTS):
    tk.Label(input_frame, text=label_text, font=TEXT_FONT,
             bg=CONCRETE_GRAY, fg=CHARCOAL).grid(row=row, column=0, sticky="w", pady=2)
    box = tk.Entry(input_frame, width=12, font=TEXT_FONT, bg=WHITE, fg=CHARCOAL)
    box.insert(0, example)
    box.grid(row=row, column=1, pady=2)
    boxes[label_text] = box

# 3. Calculate (yellow) and Reset (dark) buttons under the inputs
button_frame = tk.Frame(input_frame, bg=CONCRETE_GRAY)
button_frame.grid(row=len(INPUTS), column=0, columnspan=2, pady=10)
tk.Button(button_frame, text="Calculate", command=calculate, font=SECTION_FONT,
          bg=SAFETY_YELLOW, fg=CHARCOAL, activebackground=SAFETY_YELLOW,
          padx=10).pack(side="left", padx=5)
tk.Button(button_frame, text="Reset", command=reset, font=SECTION_FONT,
          bg=CHARCOAL, fg=WHITE, activebackground=CHARCOAL, activeforeground=WHITE,
          padx=10).pack(side="left", padx=5)

# 4. Results area on the right, filled in by Jordan's results_view.py.
#    The frame grows to fit the summary, schedule table, and weather message.
results_frame = tk.LabelFrame(window, text="Results", font=SECTION_FONT,
                              bg=CONCRETE_GRAY, fg=CHARCOAL, padx=10, pady=10)
results_frame.grid(row=1, column=1, padx=10, pady=10, sticky="n")
results_view.create_results_view(results_frame)

# 5. Start the app and keep the window open
window.mainloop()