"""MiniC parser (SPEC.md section 2).

Statements use recursive descent. Binary expressions use precedence climbing:
a table gives each operator a precedence, and parse_binary(min_prec) keeps
consuming operators whose precedence is at least min_prec. All binary
operators are left-associative, so the right operand is parsed at prec + 1.
"""
from .lexer import LexError

ParseError = LexError   # same "error: line N: ..." format

BINARY_PREC = {
    "OR": 1,
    "AND": 2,
    "EQ": 3, "NE": 3,
    "LT": 4, "LE": 4, "GT": 4, "GE": 4,
    "PLUS": 5, "MINUS": 5,
    "STAR": 6, "SLASH": 6, "PERCENT": 6,
}

TYPE_KINDS = {"INT", "BOOL", "VOID"}


class Parser:
    def __init__(self, tokens):
        self.toks = tokens
        self.i = 0

    def cur(self, k=0):
        return self.toks[min(self.i + k, len(self.toks) - 1)]

    def eat(self, kind=None):
        t = self.cur()
        if kind is not None and t.kind != kind:
            what = "end of input" if t.kind == "EOF" else repr(t.text)
            raise ParseError(t.line, f"expected {kind} but found {what}")
        self.i += 1
        return t

    def fail(self, message):
        raise ParseError(self.cur().line, message)

    # program = { function } EOF
    def parse_program(self):
        funcs = []
        while self.cur().kind != "EOF":
            funcs.append(self.parse_function())
        return ("program", *funcs)

    def parse_type(self):
        if self.cur().kind not in TYPE_KINDS:
            self.fail(f"expected a type, found {self.cur().text!r}")
        return self.eat().text

    def parse_function(self):
        ty = self.parse_type()
        name = self.eat("ID").text
        self.eat("LPAREN")
        params = []
        if self.cur().kind != "RPAREN":
            while True:
                pty = self.parse_type()
                params.append(("param", pty, self.eat("ID").text))
                if self.cur().kind != "COMMA":
                    break
                self.eat("COMMA")
        self.eat("RPAREN")
        return ("func", ty, name, ("params", *params), self.parse_block())

    def parse_block(self):
        self.eat("LBRACE")
        stmts = []
        while self.cur().kind not in ("RBRACE", "EOF"):
            stmts.append(self.parse_statement())
        self.eat("RBRACE")
        return ("block", *stmts)

    def parse_statement(self):
        k = self.cur().kind
        if k in TYPE_KINDS:
            ty = self.parse_type()
            name = self.eat("ID").text
            if self.cur().kind == "ASSIGN":
                self.eat()
                init = self.parse_expr()
                self.eat("SEMI")
                return ("var", ty, name, init)
            self.eat("SEMI")
            return ("var", ty, name)
        if k == "IF":
            self.eat()
            self.eat("LPAREN")
            cond = self.parse_expr()
            self.eat("RPAREN")
            then = self.parse_statement()
            if self.cur().kind == "ELSE":
                self.eat()
                return ("if", cond, then, self.parse_statement())
            return ("if", cond, then)
        if k == "WHILE":
            self.eat()
            self.eat("LPAREN")
            cond = self.parse_expr()
            self.eat("RPAREN")
            return ("while", cond, self.parse_statement())
        if k == "RETURN":
            self.eat()
            if self.cur().kind == "SEMI":
                self.eat()
                return ("return",)
            val = self.parse_expr()
            self.eat("SEMI")
            return ("return", val)
        if k == "PRINT":
            self.eat()
            self.eat("LPAREN")
            val = self.parse_expr()
            self.eat("RPAREN")
            self.eat("SEMI")
            return ("print", val)
        if k == "LBRACE":
            return self.parse_block()
        e = self.parse_expr()
        self.eat("SEMI")
        return ("expr", e)

    # expr = ID "=" expr | or
    def parse_expr(self):
        if self.cur().kind == "ID" and self.cur(1).kind == "ASSIGN":
            name = self.eat().text
            self.eat()
            return ("=", name, self.parse_expr())
        return self.parse_binary(1)

    def parse_binary(self, min_prec):
        left = self.parse_unary()
        while True:
            op = self.cur()
            prec = BINARY_PREC.get(op.kind)
            if prec is None or prec < min_prec:
                return left
            self.eat()
            right = self.parse_binary(prec + 1)
            left = (op.text, left, right)

    def parse_unary(self):
        k = self.cur().kind
        if k == "MINUS":
            self.eat()
            return ("neg", self.parse_unary())
        if k == "NOT":
            self.eat()
            return ("!", self.parse_unary())
        return self.parse_primary()

    def parse_primary(self):
        t = self.cur()
        if t.kind in ("NUM", "TRUE", "FALSE"):
            self.eat()
            return t.text
        if t.kind == "ID":
            self.eat()
            if self.cur().kind != "LPAREN":
                return t.text
            self.eat("LPAREN")
            args = []
            if self.cur().kind != "RPAREN":
                args.append(self.parse_expr())
                while self.cur().kind == "COMMA":
                    self.eat()
                    args.append(self.parse_expr())
            self.eat("RPAREN")
            return ("call", t.text, *args)
        if t.kind == "LPAREN":
            self.eat()
            e = self.parse_expr()
            self.eat("RPAREN")
            return e
        what = "end of input" if t.kind == "EOF" else repr(t.text)
        self.fail(f"expected an expression, found {what}")


def to_sexp(node):
    if isinstance(node, str):
        return node
    return "(" + " ".join(to_sexp(n) for n in node) + ")"


def parse(tokens):
    return Parser(tokens).parse_program()
