# NumRoot

A Python desktop application (Tkinter + Matplotlib) for solving roots of user-defined equations using four numerical methods:

1. **Bisection Method**
2. **False Position (Regula Falsi) Method**
3. **Newton-Raphson Method**
4. **Secant Method**

## Setup & Installation

Make sure you have Python 3 installed, then install the dependencies (`matplotlib` and `Pillow`):

```bash
pip install -r requirements.txt
```

## Running the App & Tests

```bash
python main.py
python -m unittest discover -s tests -v
```

## Project Structure

| File | Purpose |
| :--- | :--- |
| `math_parser.py` | Safe AST-based `f(x)` parser & numerical `f'(x)` |
| `solver_utils.py` | Shared result builder, sign checks, and root validation |
| `bisection.py` | Bisection Method implementation |
| `false_position.py` | False Position (Regula Falsi) implementation |
| `newton_raphson.py` | Newton-Raphson Method implementation |
| `secant.py` | Secant Method implementation |
| `latex_preview.py` | Live LaTeX equation formatting & Matplotlib mathtext rendering |
| `plotter.py` | Matplotlib function & root plotter + reference true-root solver |
| `gui_theme.py` | Dark/Light theme tokens, presets, and ttk style manager |
| `gui_equation.py` | Unified live-LaTeX equation input widget |
| `gui_plot.py` | Embedded Matplotlib canvas, pan/zoom, and error-zoom animations |
| `gui.py` | Main Tkinter workbench layout, solver orchestration, and table |
| `main.py` | Application entry point |
| `tests/test_numroot.py` | Automated regression test suite |

See `PROJECT_PLAN.md` for the shared contract, phase checklist, and Git workflow.
