"""MiniC lexer (SPEC.md section 1), built on one combined regular expression.

The alternatives are tried in order at each position. Python's `re` takes the
first alternative that matches, so longer operators are listed before shorter
ones (maximal munch), and keywords are recognised after matching a whole name
(keyword priority).
"""
import re
from typing import NamedTuple


class LexError(Exception):
    def __init__(self, line, message):
        super().__init__(f"error: line {line}: {message}")
        self.line = line


class Token(NamedTuple):
    kind: str
    text: str
    line: int


KEYWORDS = {"int", "bool", "void", "if", "else", "while", "return", "print", "true", "false"}

OPERATORS = [
    ("LE", "<="), ("GE", ">="), ("EQ", "=="), ("NE", "!="), ("AND", "&&"), ("OR", "||"),
    ("PLUS", "+"), ("MINUS", "-"), ("STAR", "*"), ("SLASH", "/"), ("PERCENT", "%"),
    ("LT", "<"), ("GT", ">"), ("NOT", "!"), ("ASSIGN", "="),
    ("LPAREN", "("), ("RPAREN", ")"), ("LBRACE", "{"), ("RBRACE", "}"),
    ("SEMI", ";"), ("COMMA", ","),
]

_SPEC = [
    ("SKIP", r"[ \t\r\n]+"),
    ("LINECOMMENT", r"//[^\n]*"),
    ("BLOCKCOMMENT", r"/\*.*?\*/"),
    ("UNCLOSED", r"/\*"),
    ("NAME", r"[A-Za-z_][A-Za-z0-9_]*"),
    ("NUM", r"[0-9]+"),
] + [(kind, re.escape(text)) for kind, text in OPERATORS]

_MASTER = re.compile("|".join(f"(?P<{kind}>{pattern})" for kind, pattern in _SPEC), re.DOTALL)


def tokenize(src):
    tokens = []
    line = 1
    pos = 0
    while pos < len(src):
        m = _MASTER.match(src, pos)
        if m is None:
            raise LexError(line, f"unexpected character {src[pos]!r}")
        kind, text = m.lastgroup, m.group()
        if kind == "UNCLOSED":
            raise LexError(line, "unterminated block comment")
        if kind == "NAME":
            kind = text.upper() if text in KEYWORDS else "ID"
        if kind not in ("SKIP", "LINECOMMENT", "BLOCKCOMMENT"):
            tokens.append(Token(kind, text, line))
        line += text.count("\n")
        pos = m.end()
    tokens.append(Token("EOF", "", line))
    return tokens
