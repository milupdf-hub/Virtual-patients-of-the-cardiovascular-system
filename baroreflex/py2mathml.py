"""Converts simple Python expressions into CellML 1.0 MathML.

Supports: + - * / **, numbers, names, exp(), ln(), floor(), and pw(cond, a, b) for piecewise,
with comparisons (<, >, <=, >=) and and/or in the conditions.
Usage: ecuacion("y", "a*exp(-b*x)")  ->  <apply><eq/><ci>y</ci>...</apply>
       ode("x", "(u - x)/tau")       ->  <apply><eq/><apply><diff/><bvar><ci>time</ci></bvar><ci>x</ci></apply>...</apply>
"""
import ast

CELLML_NS = "http://www.cellml.org/cellml/1.0#"
BIN = {ast.Add: "plus", ast.Sub: "minus", ast.Mult: "times", ast.Div: "divide", ast.Pow: "power"}
CMP = {ast.Lt: "lt", ast.Gt: "gt", ast.LtE: "leq", ast.GtE: "geq"}
FUN = {"exp": "exp", "ln": "ln", "floor": "floor", "abs": "abs"}


def _num(v):
    return f'<cn xmlns:cellml="{CELLML_NS}" cellml:units="dimensionless">{v!r}</cn>'


def _m(n):
    if isinstance(n, ast.Constant):
        return _num(n.value)
    if isinstance(n, ast.Name):
        return f"<ci>{n.id}</ci>"
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
        return f"<apply><minus/>{_m(n.operand)}</apply>"
    if isinstance(n, ast.BinOp):
        return f"<apply><{BIN[type(n.op)]}/>{_m(n.left)}{_m(n.right)}</apply>"
    if isinstance(n, ast.Compare):
        assert len(n.ops) == 1
        return f"<apply><{CMP[type(n.ops[0])]}/>{_m(n.left)}{_m(n.comparators[0])}</apply>"
    if isinstance(n, ast.BoolOp):
        op = "and" if isinstance(n.op, ast.And) else "or"
        return f"<apply><{op}/>" + "".join(_m(v) for v in n.values) + "</apply>"
    if isinstance(n, ast.Call):
        f = n.func.id
        if f == "pw":
            c, a, b = n.args
            return (f"<piecewise><piece>{_m(a)}{_m(c)}</piece>"
                    f"<otherwise>{_m(b)}</otherwise></piecewise>")
        return f"<apply><{FUN[f]}/>{_m(n.args[0])}</apply>"
    raise ValueError(ast.dump(n))


def expr(s):
    return _m(ast.parse(s, mode="eval").body)


def ecuacion(var, s):
    return f"<apply><eq/><ci>{var}</ci>{expr(s)}</apply>"


def ode(var, s, t="time"):
    return f"<apply><eq/><apply><diff/><bvar><ci>{t}</ci></bvar><ci>{var}</ci></apply>{expr(s)}</apply>"


def math(*eqs):
    return '<math xmlns="http://www.w3.org/1998/Math/MathML">' + "".join(eqs) + "</math>"
