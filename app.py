# app.py - Concrete Pour Planner
# Sandy's part: the window, the input boxes, and the Calculate and Reset buttons.

import tkinter as tk
from tkinter import messagebox

# colors for a simple construction look
CONCRETE_GRAY = "#d9d9d6"   # window background
CHARCOAL = "#2f2f2f"        # text color
SAFETY_YELLOW = "#f2b705"   # header and Calculate button
WHITE = "#ffffff"           # input boxes


# fonts
TITLE_FONT = ("Segoe UI", 18, "bold")
SECTION_FONT = ("Segoe UI", 12, "bold")
TEXT_FONT = ("Segoe UI", 11)


# Each input: (label the user sees, example value from spec.md)
INPUTS = [
    ("Slab length (ft)", "40"),
    ("Slab width (ft)", "30"),
    ("Slab thickness (in)", "4"),
    ("Waste allowance (%)", "10"),
    ("Truck capacity (yd³)", "10"),
    ("Placement rate (yd³/hr)", "30"),
    ("Start time (h:mm AM/PM)", "7:00 AM"),
    ("Air temperature (°F)", "75"),
    ("Concrete price ($/yd³)", "165"),
]


def reset():
    """Clear every input box."""
    for box in boxes.values():
        box.delete(0, tk.END)


def calculate():
    """Placeholder until calculations.py and results_view.py are ready."""
    messagebox.showinfo("Calculate", "The calculations are not connected yet.")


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
for row, (label_text, example) in enumerate(INPUTS):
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

# 4. Empty results area on the right (Jordan's results_view.py will go here)
results_frame = tk.LabelFrame(window, text="Results", font=SECTION_FONT,
                              bg=CONCRETE_GRAY, fg=CHARCOAL,
                              padx=10, pady=10, width=400, height=300)
results_frame.grid(row=1, column=1, padx=10, pady=10, sticky="n")
results_frame.grid_propagate(False)

# 5. Start the app and keep the window open
window.mainloop()