"""Print an AST as an S-expression (SPEC.md, section 3.2).

Represent a node as a tuple or list whose first element is its label,
and a leaf (a number, true/false or a name) as a string:

    ("func", "int", "f", ("params",), ("block", ("return", ("+", "1", ("*", "2", "3")))))

sexp() prints that as (func int f (params) (block (return (+ 1 (* 2 3))))).
You may use your own classes instead; then write your own printer.
"""


def sexp(node):
    if isinstance(node, str):
        return node
    if isinstance(node, (tuple, list)):
        return "(" + " ".join(sexp(child) for child in node) + ")"
    raise TypeError(f"cannot print {node!r} as an S-expression")
