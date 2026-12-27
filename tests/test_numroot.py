import math
import tkinter as tk
import unittest

from bisection import bisection
from false_position import false_position
from gui import NumRootApp
from latex_preview import expr_to_latex, render_latex_image
from math_parser import make_function, numerical_derivative, preprocess_expression
from newton_raphson import newton_raphson
from plotter import evaluate_curve, find_true_root
from secant import secant


class TestMathParserAndLatex(unittest.TestCase):
    def test_log10_log2_and_implicit_multiplication(self):
        self.assertAlmostEqual(make_function("log10(x) - 1")(10), 0.0, places=12)
        self.assertAlmostEqual(make_function("log2(x) - 3")(8), 0.0, places=12)
        self.assertAlmostEqual(make_function("2x^3 - 4")(2), 12.0, places=12)
        self.assertAlmostEqual(make_function("1e-5*x - 1")(1e5), 0.0, places=12)
        self.assertAlmostEqual(make_function("2e^x - 2")(0), 0.0, places=12)
        self.assertAlmostEqual(make_function("f(x) = sin(x)cos(x)")(0), 0.0, places=12)
        self.assertAlmostEqual(make_function("x(x - 1)")(3), 6.0, places=12)
        self.assertEqual(preprocess_expression("log10(x) - 1"), "log10(x) - 1")

    def test_sandbox_and_overflow_protection(self):
        for bad in (
            "(lambda: ().__class__.__base__.__subclasses__().__len__()) ()",
            "(x for x in (1, 2))", "().__class__", "sin + 1", "'hello'", "True + x", "z + 1",
        ):
            with self.subTest(payload=bad), self.assertRaises(ValueError):
                make_function(bad)
        with self.assertRaises(OverflowError):
            make_function("10^100000")(1.0)

    def test_derivative_and_latex_preview(self):
        self.assertAlmostEqual(numerical_derivative(make_function("x^3 - 2*x - 5"), 2.0), 10.0, places=5)
        self.assertEqual(expr_to_latex("log10(x) - 1"), r"\log_{10}\left(x\right) - 1")
        self.assertEqual(expr_to_latex("log2(x) - 3"), r"\log_{2}\left(x\right) - 3")
        img = render_latex_image(expr_to_latex("x^5 - 3*x^4 + 2*x^3 - 7*x^2 + 11*x - 13 + sin(x) + cos(x)"))
        self.assertTrue(img.width > 0 and img.height > 0)


class TestSolvers(unittest.TestCase):
    def test_standard_convergence_and_exact_initial_roots(self):
        f = make_function("x^3 - 2*x - 5")
        for res in (
            bisection(f, 2.0, 3.0, 1e-6, 100),
            false_position(f, 2.0, 3.0, 1e-6, 100),
            newton_raphson(f, 2.5, 1e-8, 50),
            secant(f, 2.0, 3.0, 1e-8, 50),
        ):
            self.assertTrue(res["converged"], res)
            self.assertAlmostEqual(res["root"], 2.0945514815423265, places=5)

        res_nr = newton_raphson(make_function("x^2"), 0.0, 1e-6, 50)
        self.assertTrue(res_nr["converged"] and res_nr["root"] == 0.0)
        f_quad = make_function("x^2 - 4")
        res_sec = secant(f_quad, 2.0, -2.0, 1e-6, 50)
        self.assertTrue(res_sec["converged"] and res_sec["root"] == 2.0)
        self.assertFalse(bisection(f_quad, 3.0, 4.0, 1e-4, 50)["converged"])
        self.assertFalse(newton_raphson(f_quad, 0.0, 1e-4, 50)["converged"])
        self.assertFalse(bisection(f_quad, 1.0, 3.0, 1e-4, 0)["converged"])

    def test_multiplicity_scaling_and_asymptotes(self):
        f_quartic = make_function("(x - 2)^4")
        for res in (newton_raphson(f_quartic, 2.5, 1e-4, 150), secant(f_quartic, 2.5, 2.2, 1e-4, 150)):
            self.assertTrue(res["converged"], res)
            self.assertAlmostEqual(res["root"], 2.0, places=2)

        nr_tiny = newton_raphson(make_function("1e-10 * (x - 2)^2"), 2.5, 1e-4, 150)
        self.assertTrue(nr_tiny["converged"] and abs(nr_tiny["root"] - 2.0) < 1e-3)

        b_flat = bisection(make_function("1e-6 * (x - 2)"), 0.0, 10.0, 1e-4, 100)
        self.assertTrue(b_flat["converged"] and abs(b_flat["root"] - 2.0) < 1e-3)

        fp_tiny = false_position(make_function("1e-13 * (x - 2)"), 0.0, 4.0, 1e-15, 50)
        self.assertTrue(fp_tiny["converged"] and abs(fp_tiny["root"] - 2.0) < 1e-10)

        self.assertFalse(bisection(make_function("1 / (x - 2.3)"), 1.0, 3.0, 1e-4, 50)["converged"])
        f_exp = make_function("exp(x)")
        self.assertFalse(newton_raphson(f_exp, -10.0, 1e-4, 50)["converged"])
        self.assertFalse(secant(f_exp, -10.0, -9.0, 1e-4, 50)["converged"])


class TestPlotterAndGui(unittest.TestCase):
    def test_plotter_true_root_and_curve_sampling(self):
        self.assertIsNone(find_true_root(make_function("1 / (x - 2)"), approx_root=2.01, guesses=[1.0, 3.0]))
        tr_tan = find_true_root(make_function("tan(x)"), approx_root=1.57, guesses=[1.0, 2.0])
        if tr_tan is not None:
            self.assertGreater(abs(tr_tan - math.pi / 2), 0.1)
            self.assertLess(abs(math.tan(tr_tan)), 1e-6)
        self.assertAlmostEqual(
            find_true_root(make_function("x^3 - 2*x - 5"), approx_root=2.1, guesses=[2.0, 3.0]),
            2.0945514815423265, places=10,
        )
        _, ys_exp = evaluate_curve(make_function("exp(x) - 2"), -3.0, 7.0)
        self.assertTrue(all(math.isfinite(y) for y in ys_exp))
        _, ys_pole = evaluate_curve(make_function("1 / (x - 2)"), 0.0, 4.0)
        self.assertTrue(any(not math.isfinite(y) for y in ys_pole))

    def test_gui_theme_toggle_inspection_reset_and_copy(self):
        root = tk.Tk()
        root.withdraw()
        try:
            app = NumRootApp(root)
            app._solve(animate=False)
            app._copy_root()
            self.assertGreater(len(root.clipboard_get()), 8)

            app.tree.selection_set("0")
            app._on_table_row_select()
            self.assertEqual(app.inspected_iid, "0")
            app._replay_error_zoom()
            app.plot.cancel_animation()
            self.assertIsNone(app.inspected_iid)
            self.assertIsNone(app.inspected_point)

            app.expr_var.set("x^2 - 4")
            app.param1_var.set("2")
            app.param2_var.set("3")
            app._solve(animate=False)
            app._toggle_theme()
            self.assertEqual(app.true_err_val.cget("fg"), app.theme.colors["true_fg"])
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
