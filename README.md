# NumRoot

A Python desktop application (Tkinter + Matplotlib) for solving roots of user-defined equations using four numerical methods:

1. **Bisection Method**
2. **False Position (Regula Falsi) Method**
3. **Newton-Raphson Method**
4. **Secant Method**

## Setup & Installation

Make sure you have Python 3 installed, then install the only required external library (`matplotlib`):

```bash
pip install -r requirements.txt
```

## Running the App

```bash
python main.py
```

## Project Structure & Team Roles

| File | Owner | Purpose |
| :--- | :--- | :--- |
| `math_parser.py` | Member 1 | Parses `f(x)` expressions into callable Python functions |
| `bisection.py` | Member 1 | Bisection Method implementation |
| `false_position.py` | Member 1 | False Position Method implementation |
| `newton_raphson.py` | Member 2 | Newton-Raphson Method implementation |
| `secant.py` | Member 2 | Secant Method implementation |
| `plotter.py` | Member 3 | Matplotlib function & root plotter |
| `gui.py` | Member 3 | Tkinter GUI, inputs, and iteration table |
| `main.py` | Member 3 | Application entry point |

See `PROJECT_PLAN.md` for the full shared contract, phase checklist, and Git workflow.
