"""TH1, part 1: the lexer (SPEC.md, section 1).

Reads the program text one character at a time and cuts it into tokens.
Rule 1: always take the longest token possible (maximal munch).
Rule 2: if a word is a keyword, it is the keyword, not an ID.
"""
from dataclasses import dataclass

from .errors import MiniCError

KEYWORDS = {
    "int": "INT", "bool": "BOOL", "void": "VOID",
    "if": "IF", "else": "ELSE", "while": "WHILE",
    "return": "RETURN", "print": "PRINT",
    "true": "TRUE", "false": "FALSE",
}

# We check these before the one-character symbols,
# so "<=" becomes one token, not "<" and "=".
TWO_CHAR_TOKENS = {
    "<=": "LE", ">=": "GE", "==": "EQ", "!=": "NE", "&&": "AND", "||": "OR",
}

ONE_CHAR_TOKENS = {
    "+": "PLUS", "-": "MINUS", "*": "STAR", "/": "SLASH", "%": "PERCENT",
    "<": "LT", ">": "GT", "!": "NOT", "=": "ASSIGN",
    "(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE",
    ";": "SEMI", ",": "COMMA",
}


LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_"
DIGITS = "0123456789"


@dataclass
class Token:
    kind: str      # what type of token: "ID", "NUM", "LE", "EOF" ...
    text: str      # the exact characters: "count", "42", "<=" ("" for EOF)
    line: int      # the line number where the token is


def tokenize(src: str) -> list[Token]:
    """Cut the text into tokens. The last token is always EOF."""
    tokens = []
    i = 0          # where we are in the text
    line = 1       # which line we are on

    while i < len(src):
        c = src[i]

        # Enter: no token, but we are now on the next line
        if c == "\n":
            line += 1
            i += 1

        # space, tab or \r: just skip it
        elif c == " " or c == "\t" or c == "\r":
            i += 1

        # // comment: skip until Enter, or until the file ends
        # (we stop before the Enter, so the Enter part above still counts the line)
        elif src[i:i + 2] == "//":
            while i < len(src) and src[i] != "\n":
                i += 1

        # /* comment */: jump to the first */
        elif src[i:i + 2] == "/*":
            end = src.find("*/", i + 2)       # where is the first */ ? (-1 = not found)
            if end == -1:
                raise MiniCError(line, "comment is never closed")
            line += src.count("\n", i, end)   # count the Enters inside the comment
            i = end + 2                       # jump past the */

        # a word: read the whole word, then check if it is a keyword
        elif c in LETTERS:
            start = i
            while i < len(src) and (src[i] in LETTERS or src[i] in DIGITS):
                i += 1
            word = src[start:i]
            if word in KEYWORDS:
                tokens.append(Token(KEYWORDS[word], word, line))
            else:
                tokens.append(Token("ID", word, line))

        # a number: read all the digits
        elif c in DIGITS:
            start = i
            while i < len(src) and src[i] in DIGITS:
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

        # anything else is not allowed: @, #, $, a single & or a single |
        else:
            raise MiniCError(line, "bad character " + repr(c))

    tokens.append(Token("EOF", "", line))
    return tokens
