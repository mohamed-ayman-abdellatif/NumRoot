# Numerical Methods GUI — Team of 3 Project Plan

## 1. Project Overview & Tech Stack

A desktop application where a user can type any mathematical function $f(x)$, pick one of four root-finding methods, enter the required parameters, and view the final root, step-by-step iteration table, and a plotted graph of the function.

- **Language:** Python 3
- **GUI:** Standard `tkinter` + `ttk` (built into Python — zero install)
- **Equation Processing:** Pure Python (`math` module + safe `eval` with `^` converted to `**`)
- **Derivative (for Newton-Raphson):** Automatic numerical derivative using the central difference formula:
  $$f'(x) \approx \frac{f(x + h) - f(x - h)}{2h} \quad (h = 10^{-6})$$
- **Graphing:** `matplotlib` (the only external library to install: `pip install matplotlib`)
- **Collaboration:** Git CLI + GitHub Pull Requests

---

## 2. Project File Structure

Every team member owns **separate `.py` files**. This avoids Git merge conflicts and makes it crystal clear who built what.

```text
numirical_project/
├── main.py              # Entry point that launches the app (Member 3)
├── gui.py               # Tkinter window, inputs, iteration table (Member 3)
├── math_parser.py       # Parses f(x) string & computes numerical f'(x) (Member 1)
├── bisection.py         # Bisection Method algorithm (Member 1)
├── false_position.py    # False Position (Regula Falsi) algorithm (Member 1)
├── newton_raphson.py    # Newton-Raphson algorithm (Member 2)
├── secant.py            # Secant Method algorithm (Member 2)
├── plotter.py           # Plots f(x), x-axis, and the found root with Matplotlib (Member 2)
├── requirements.txt     # Just contains: matplotlib
└── README.md            # How to install and run the project
```

---

## 3. Team Roles & Ownership

| Member | Owned Files | Core Responsibilities |
| :--- | :--- | :--- |
| **Member 1** *(Bracketing & Math)* | `math_parser.py`<br>`bisection.py`<br>`false_position.py` | - Convert user equation text (e.g. `x^3 - 2*x - 5`, `sin(x)`) into a callable Python function `f(x)`<br>- Implement numerical derivative `df(x)`<br>- Implement Bisection & False Position with bracket validation (`f(a) * f(b) < 0`) |
| **Member 2** *(Open Methods & Graph)* | `newton_raphson.py`<br>`secant.py`<br>`plotter.py` | - Implement Newton-Raphson (using `df(x)` from `math_parser.py`)<br>- Implement Secant Method<br>- Handle division-by-zero checks (`f'(x) == 0` or `f(x1) - f(x0) == 0`)<br>- Plot `f(x)`, the $y = 0$ line, and highlight the root on a Matplotlib chart |
| **Member 3** *(GUI & Integration)* | `gui.py`<br>`main.py` | - Build the Tkinter window: equation input, method dropdown, dynamic parameter inputs (changes based on chosen method), tolerance & max iterations<br>- Display final result summary + scrollable iteration table (`ttk.Treeview`)<br>- Embed/display Member 2's Matplotlib plot<br>- Connect all 4 methods and show friendly error popups (`messagebox.showerror`) |

---

## 4. The "Shared Contract" (Agree on This BEFORE Coding!)

To make sure Member 3's GUI works smoothly with Member 1 & Member 2's math files without rewriting code later, **all 4 methods must follow the exact same input/output format**.

### A. `math_parser.py` Functions (Member 1)
- `make_function(expr_str)` -> returns a callable Python function `f(x)`. Raises `ValueError` if the equation is invalid.
- `numerical_derivative(f, x, h=1e-6)` -> returns `(f(x + h) - f(x - h)) / (2 * h)`.

### B. Method Function Signatures (Members 1 & 2)
- `bisection(f, a, b, tol, max_iter)`
- `false_position(f, a, b, tol, max_iter)`
- `newton_raphson(f, x0, tol, max_iter)`
- `secant(f, x0, x1, tol, max_iter)`

### C. Standard Return Dictionary (All 4 Methods)
Every method returns a Python dictionary with the exact same keys:

```python
{
    "root": 2.094551,           # Final estimated root (float)
    "f_root": 0.000002,         # f(root) value (float)
    "iterations": 12,           # Total iterations performed (int)
    "converged": True,          # True if stopped within tolerance, False if hit max_iter
    "headers": ["Iter", "a", "b", "xr", "f(xr)", "Error"],  # Column names for the GUI table
    "rows": [                   # List of rows (one list per iteration)
        [1, 2.0, 3.0, 2.5, 5.625, None],
        [2, 2.0, 2.5, 2.25, 1.8906, 0.25],
    ],
    "error_message": None       # String message if invalid (e.g. "f(a) and f(b) must have opposite signs")
}
```

### D. `plotter.py` Function (Member 2)
- `plot_function(f, root, x_min, x_max)` -> returns a Matplotlib `Figure` object so Member 3 can embed it inside Tkinter (or display it in a popup figure window).

---

## 5. Phase-by-Phase Execution Plan

### Phase 1: Setup & Agreement (All 3 Together)
- [ ] Install Python 3 and verify `python --version` works on all 3 laptops.
- [ ] Install Matplotlib on all 3 laptops: `pip install matplotlib`.
- [ ] Member 3 creates the GitHub repository, adds `requirements.txt`, `README.md`, and empty placeholder `.py` files, and invites Members 1 & 2 as collaborators.
- [ ] Members 1 & 2 clone the repo to their laptops.
- [ ] Review Section 4 (The Shared Contract) together so everyone agrees on the exact function names and return dictionary.

### Phase 2: Build Independently (Parallel Work)
Each member creates their own Git branch and builds & tests their own files using simple `print()` tests at the bottom of their files (`if __name__ == "__main__":`):

- **Member 1 (Branch: `feature/bracketing-and-parser`):**
  1. Build `math_parser.py` and test it with `x^3 - 2*x - 5`, `cos(x) - x`, `exp(-x) - x`.
  2. Build `bisection.py` and verify output against hand calculations.
  3. Build `false_position.py` and verify output against hand calculations.
  4. Push branch and open a Pull Request (PR) on GitHub.

- **Member 2 (Branch: `feature/open-methods-and-plot`):**
  1. Build `newton_raphson.py` (while waiting for Member 1's parser, test with a simple `def f(x): return x**3 - 2*x - 5`).
  2. Build `secant.py` and verify output against hand calculations.
  3. Build `plotter.py` to plot `f(x)`, draw a horizontal line at `y = 0`, and mark the root with a red dot.
  4. Push branch and open a Pull Request (PR) on GitHub.

- **Member 3 (Branch: `feature/tkinter-gui`):**
  1. Build the Tkinter layout in `gui.py`:
     - Top bar: Equation input box + Method dropdown (`Bisection`, `False Position`, `Newton-Raphson`, `Secant`)
     - Middle bar: Dynamic inputs (show `a, b` for Bracketing; `x0` for Newton-Raphson; `x0, x1` for Secant) + Tolerance + Max Iterations + **Solve** button
     - Bottom section: Result summary label + `ttk.Treeview` iteration table + Graph area
  2. Test the UI with dummy/fake data first so you don't have to wait for Members 1 & 2.
  3. Push branch and open a Pull Request (PR) on GitHub.

### Phase 3: Merge & Connect Everything
- [ ] Review and merge Member 1's PR into `main` first (since `math_parser.py` is used by others).
- [ ] Member 2 pulls `main`, connects `newton_raphson.py` to `math_parser.numerical_derivative`, and merges their PR into `main`.
- [ ] Member 3 pulls `main`, connects the **Solve** button in `gui.py` to all 4 methods + `math_parser.py` + `plotter.py`, and merges the final integration PR into `main`.
- [ ] All 3 teammates pull `main` and run `python main.py` on their own laptops to confirm it launches cleanly.

### Phase 4: Testing & Edge-Case Hardening (All 3 Together)
Test the finished GUI against all of these cases and fix any crashes:
- [ ] **Standard polynomials:** `x^3 - 2*x - 5` (root $\approx 2.09455$)
- [ ] **Trig & exponential functions:** `cos(x) - x` (root $\approx 0.73909$), `exp(-x) - x` (root $\approx 0.56714$)
- [ ] **Bad bracket:** Bisection / False Position where `f(a)` and `f(b)` have the **same sign** -> should show a clear error message, not crash.
- [ ] **Zero derivative:** Newton-Raphson starting at `x0 = 0` for `x^2 - 4` -> should catch `f'(x) == 0` and show an error message.
- [ ] **Invalid inputs:** Empty equation, letters in tolerance box, `max_iter <= 0`, syntax error like `x^^2` -> should show friendly `messagebox.showerror` popups.
- [ ] **Non-convergence:** Function with no real root like `x^2 + 1` -> should stop cleanly at `max_iter` and tell the user it did not converge.

### Phase 5: Week 15 Oral Defense Preparation (CRITICAL)
Remember the grading rule: **if any member cannot explain the code, the grade is ZERO.**

1. **The "Teach-Back" Meeting (60–90 mins):**
   - Member 1 walks Members 2 & 3 line-by-line through `math_parser.py`, `bisection.py`, and `false_position.py`.
   - Member 2 walks Members 1 & 3 line-by-line through `newton_raphson.py`, `secant.py`, and `plotter.py`.
   - Member 3 walks Members 1 & 2 line-by-line through `gui.py` and `main.py`.
2. **Mock Q&A Practice:** Make sure **every single member** can answer these 6 questions out loud without reading notes:
   - *How does your app turn the text `"x^3 - 2*x - 5"` into a Python function?*
   - *How does Newton-Raphson get $f'(x)$ if the user only enters $f(x)$?*
   - *What is the difference between Bisection and False Position?* (Midpoint vs linear interpolation/secant line between `a` and `b`)
   - *What is the difference between Newton-Raphson and Secant?* (Uses derivative $f'(x)$ vs approximates slope using two points $x_0, x_1$)
   - *What happens if the user enters an interval `[a, b]` with no sign change in Bisection?*
   - *Walk me through what happens from the moment I click the "Solve" button until the table and graph appear.*

---

## 6. Beginner Git CLI & Pull Request Cheatsheet

Run these commands inside your project folder in the terminal:

### First-Time Setup (Once per laptop)
```bash
git clone <YOUR_GITHUB_REPO_URL>
cd numirical_project
```

### Starting Your Task (Create Your Branch)
```bash
git checkout main
git pull origin main
git checkout -b feature/your-task-name
```

### Saving & Uploading Your Work
```bash
git status
git add your_file.py
git commit -m "Implement bisection method"
git push -u origin feature/your-task-name
```

### Opening a Pull Request (On GitHub Website)
1. Open your repository on GitHub.
2. Click the green **"Compare & pull request"** button.
3. Write a 1-sentence summary of what you added and click **"Create pull request"**.
4. Have a teammate click **"Merge pull request"** after reviewing your code.

### Getting Teammates' Merged Code
```bash
git checkout main
git pull origin main
```

---

## 7. Quick "C-to-Python" Bridge for the Team

Since your team already knows Standard C, you only need ~15 minutes to feel comfortable reading and writing Python for this project:

| Concept | Standard C | Python |
| :--- | :--- | :--- |
| **Variables** | `double x = 2.5;` | `x = 2.5` (no types, no semicolons) |
| **Blocks** | `{ ... }` curly braces | Indentation (4 spaces) + `:` |
| **Functions** | `double f(double x) { return x*x; }` | `def f(x): return x**2` |
| **Power** | `pow(x, 3)` | `x ** 3` |
| **Math functions** | `#include <math.h>` -> `sin(x)`, `fabs(x)` | `import math` -> `math.sin(x)`, `abs(x)` |
| **For loop** | `for (int i = 1; i <= max_iter; i++)` | `for i in range(1, max_iter + 1):` |
| **If / Else** | `if (fa * fb >= 0) { ... }` | `if fa * fb >= 0:` |
| **Arrays / Lists** | `double rows[100][6];` | `rows = []` then `rows.append([i, a, b, xr, fxr, err])` |
| **Structs** | `struct Result { double root; int iter; };` | Dictionary: `{"root": xr, "iterations": i}` |
| **Print** | `printf("Root = %f\n", root);` | `print(f"Root = {root}")` |

