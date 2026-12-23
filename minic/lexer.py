"""TH1, part 1: the lexer (SPEC.md, section 1).

Reads the source text one character at a time and makes a list of tokens.
Two rules: take the longest match (maximal munch), then keywords win over ID.
"""
from dataclasses import dataclass

from .errors import MiniCError

KEYWORDS = {
    "int": "INT", "bool": "BOOL", "void": "VOID",
    "if": "IF", "else": "ELSE", "while": "WHILE",
    "return": "RETURN", "print": "PRINT",
    "true": "TRUE", "false": "FALSE",
}

# Checked first, so that "<=" is one token and not "<" then "=".
TWO_CHAR_TOKENS = {
    "<=": "LE", ">=": "GE", "==": "EQ", "!=": "NE", "&&": "AND", "||": "OR",
}

ONE_CHAR_TOKENS = {
    "+": "PLUS", "-": "MINUS", "*": "STAR", "/": "SLASH", "%": "PERCENT",
    "<": "LT", ">": "GT", "!": "NOT", "=": "ASSIGN",
    "(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE",
    ";": "SEMI", ",": "COMMA",
}


@dataclass
class Token:
    kind: str      # e.g. "ID", "LE", "EOF"
    text: str      # the lexeme, e.g. "count", "<=", "" for EOF
    line: int      # line on which the token starts (from 1)


def tokenize(src: str) -> list[Token]:
    """Return the tokens of src, ending with an EOF token."""
    tokens = []
    i = 0          # position in src
    line = 1       # current line number

    while i < len(src):
        c = src[i]

        # newline: no token, next line
        if c == "\n":
            line += 1
            i += 1

        # space, tab, carriage return: skip
        elif c == " " or c == "\t" or c == "\r":
            i += 1

        # // comment: skip to the end of the line (or the end of the file)
        elif src[i:i + 2] == "//":
            while i < len(src) and src[i] != "\n":
                i += 1

        # /* comment */: skip to the first */ and count the newlines inside
        elif src[i:i + 2] == "/*":
            end = src.find("*/", i + 2)
            if end == -1:
                raise MiniCError(line, "comment is never closed")
            line += src.count("\n", i, end)
            i = end + 2

        # a word: keyword or ID
        elif c.isalpha() or c == "_":
            start = i
            while i < len(src) and (src[i].isalnum() or src[i] == "_"):
                i += 1
            word = src[start:i]
            if word in KEYWORDS:
                tokens.append(Token(KEYWORDS[word], word, line))
            else:
                tokens.append(Token("ID", word, line))

        # a number
        elif c.isdigit():
            start = i
            while i < len(src) and src[i].isdigit():
                i += 1
            tokens.append(Token("NUM", src[start:i], line))

        # a two-character operator, like <= or &&
        elif src[i:i + 2] in TWO_CHAR_TOKENS:
            text = src[i:i + 2]
            tokens.append(Token(TWO_CHAR_TOKENS[text], text, line))
            i += 2

        # a one-character symbol, like + or ;
        elif c in ONE_CHAR_TOKENS:
            tokens.append(Token(ONE_CHAR_TOKENS[c], c, line))
            i += 1

        # anything else is not allowed, for example @, # or a single &
        else:
            raise MiniCError(line, "bad character " + repr(c))

    tokens.append(Token("EOF", "", line))
    return tokens
