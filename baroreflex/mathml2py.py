"""Converts the MathML equations of a CellML 1.0 file into readable Python text."""
import sys
from lxml import etree
M = "{http://www.w3.org/1998/Math/MathML}"
OPS = {"plus": "+", "minus": "-", "times": "*", "divide": "/", "power": "**",
       "gt": ">", "lt": "<", "geq": ">=", "leq": "<=", "eq": "==", "and": " and ", "or": " or "}
def conv(e):
    tag = etree.QName(e).localname
    if tag == "ci": return e.text.strip()
    if tag == "cn":
        t = "".join(e.itertext()).strip()
        if e.get("type") == "e-notation":
            parts = [x.strip() for x in e.itertext() if x.strip()]
            return f"{parts[0]}e{parts[1]}"
        return t
    if tag in ("exponentiale",): return "e"
    if tag == "pi": return "pi"
    if tag == "true": return "True"
    if tag == "false": return "False"
    if tag == "piecewise":
        out = []
        oth = None
        for p in e:
            n = etree.QName(p).localname
            if n == "piece":
                v, c = list(p)
                out.append(f"({conv(v)}) if ({conv(c)})")
            elif n == "otherwise":
                oth = conv(list(p)[0])
        return "(" + " else ".join(out) + f" else ({oth}))"
    if tag == "apply":
        ch = list(e)
        op = etree.QName(ch[0]).localname
        args = [c for c in ch[1:] if etree.QName(c).localname not in ("bvar", "degree", "logbase")]
        if op == "diff":
            return f"d({conv(args[0])})/dt"
        if op in OPS:
            if op == "minus" and len(args) == 1: return f"(-{conv(args[0])})"
            if op == "eq" and len(args) == 2: return f"{conv(args[0])} = {conv(args[1])}"
            return "(" + OPS[op].join(conv(a) for a in args) + ")"
        if op in ("exp", "floor", "abs", "ln", "sqrt", "sin", "cos", "tanh"):
            return f"{op}({conv(args[0])})"
        if op == "rem": return f"rem({conv(args[0])}, {conv(args[1])})"
        if op == "root": return f"sqrt({conv(args[0])})"
        if op == "not": return f"(not {conv(args[0])})"
        return f"{op}(" + ", ".join(conv(a) for a in args) + ")"
    return f"<{tag}>"
def main(ruta):
    doc = etree.parse(ruta)
    for comp in doc.getroot().iter("{*}component"):
        maths = comp.findall("{http://www.w3.org/1998/Math/MathML}math")
        if not maths:
            continue
        print(f"## {comp.get('name')}")
        for m in maths:
            for eq in m:
                print("   ", conv(eq))


if __name__ == "__main__":
    main(sys.argv[1])
