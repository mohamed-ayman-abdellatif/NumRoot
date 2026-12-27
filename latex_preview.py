import ast
import io

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image, ImageChops

from math_parser import preprocess_expression

PREC_ADD, PREC_MUL, PREC_UNARY, PREC_POW, PREC_ATOM = 1, 2, 3, 4, 5

FUNC_LATEX = {
    "sin": r"\sin", "cos": r"\cos", "tan": r"\tan",
    "asin": r"\arcsin", "acos": r"\arccos", "atan": r"\arctan",
    "sinh": r"\sinh", "cosh": r"\cosh", "tanh": r"\tanh",
    "ln": r"\ln", "log": r"\ln", "log10": r"\log_{10}", "log2": r"\log_{2}",
}


def _wrap(text, child_prec, parent_prec, strict=False):
    return rf"\left({text}\right)" if (child_prec < parent_prec or (strict and child_prec <= parent_prec)) else text


def _is_num(node):
    return isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool)


def _node_to_latex(node):
    if _is_num(node):
        val = node.value
        return (str(int(val)) if isinstance(val, float) and val.is_integer() else str(val)), PREC_ATOM
    if isinstance(node, ast.Name):
        return (r"\pi" if node.id == "pi" else node.id), PREC_ATOM
    if isinstance(node, ast.UnaryOp):
        tex, prec = _node_to_latex(node.operand)
        inner = _wrap(tex, prec, PREC_UNARY)
        if isinstance(node.op, ast.USub):
            return f"-{inner}", PREC_UNARY
        if isinstance(node.op, ast.UAdd):
            return f"+{inner}", PREC_UNARY
        raise ValueError("Unsupported unary operator")
    if isinstance(node, ast.BinOp):
        l_tex, l_prec = _node_to_latex(node.left)
        r_tex, r_prec = _node_to_latex(node.right)
        if isinstance(node.op, ast.Add):
            return f"{l_tex} + {r_tex}", PREC_ADD
        if isinstance(node.op, ast.Sub):
            return f"{l_tex} - {_wrap(r_tex, r_prec, PREC_ADD, strict=True)}", PREC_ADD
        if isinstance(node.op, ast.Mult):
            lw, rw = _wrap(l_tex, l_prec, PREC_MUL), _wrap(r_tex, r_prec, PREC_MUL)
            if _is_num(node.left) and not _is_num(node.right):
                return f"{lw}{rw}", PREC_MUL
            if isinstance(node.right, (ast.Name, ast.Call)):
                return f"{lw} {rw}", PREC_MUL
            return rf"{lw} \cdot {rw}", PREC_MUL
        if isinstance(node.op, ast.Div):
            return rf"\frac{{{l_tex}}}{{{r_tex}}}", PREC_MUL
        if isinstance(node.op, ast.Pow):
            return f"{{{_wrap(l_tex, l_prec, PREC_POW, strict=True)}}}^{{{r_tex}}}", PREC_POW
        raise ValueError("Unsupported binary operator")
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        fn = node.func.id
        args = [_node_to_latex(arg)[0] for arg in node.args]
        if not args:
            raise ValueError("Function call requires an argument")
        if fn == "sqrt" and len(args) == 1:
            return rf"\sqrt{{{args[0]}}}", PREC_ATOM
        if fn == "exp" and len(args) == 1:
            return f"e^{{{args[0]}}}", PREC_POW
        if fn in ("abs", "fabs") and len(args) == 1:
            return rf"\left|{args[0]}\right|", PREC_ATOM
        if fn == "pow" and len(args) == 2:
            b_tex, b_prec = _node_to_latex(node.args[0])
            return f"{{{_wrap(b_tex, b_prec, PREC_POW, strict=True)}}}^{{{args[1]}}}", PREC_POW
        if fn in FUNC_LATEX and len(args) == 1:
            return rf"{FUNC_LATEX[fn]}\left({args[0]}\right)", PREC_ATOM
        return rf"\mathrm{{{fn}}}\left({', '.join(args)}\right)", PREC_ATOM
    raise ValueError("Unsupported expression")


def expr_to_latex(expr_str):
    """Convert a user equation string into a clean LaTeX math string without '$' delimiters."""
    tree = ast.parse(preprocess_expression(expr_str), mode="eval")
    return _node_to_latex(tree.body)[0]


def render_latex_image(
    latex_expr, fg_color="#F1F5F9", bg_color="#0E1420",
    dpi=150, max_width_px=310, max_height_px=54, include_lhs=False,
):
    """Render a LaTeX math string as a tightly cropped PIL Image via Matplotlib mathtext."""
    full_math = rf"$f(x) = {latex_expr}$" if include_lhs else rf"${latex_expr}$"
    fontsize = 11.5 if len(latex_expr) <= 34 else (10.0 if len(latex_expr) <= 56 else 8.8)
    fig = Figure(figsize=(min(14.0, max(5.6, len(latex_expr) * 0.14)), 0.9), dpi=dpi, facecolor=bg_color)
    canvas = FigureCanvasAgg(fig)
    fig.text(0.01, 0.5, full_math, color=fg_color, fontsize=fontsize, va="center", ha="left")

    buf = io.BytesIO()
    canvas.print_png(buf)
    buf.seek(0)
    img = Image.open(buf).convert("RGB")
    bbox = ImageChops.difference(img, Image.new("RGB", img.size, bg_color)).getbbox()
    if bbox:
        pad = max(4, int(round(dpi * 0.04)))
        img = img.crop((max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(img.width, bbox[2] + pad), min(img.height, bbox[3] + pad)))
    if img.width > max_width_px or img.height > max_height_px:
        scale = min(max_width_px / img.width, max_height_px / img.height)
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.LANCZOS)
    return img
