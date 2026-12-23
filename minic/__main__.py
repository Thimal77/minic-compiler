"""Command line: python3 -m minic tokens FILE  |  python3 -m minic parse FILE"""
import sys

from .errors import MiniCError
from .lexer import tokenize
from .parser import parse
from .sexp import sexp


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] not in ("tokens", "parse"):
        print("usage: python3 -m minic (tokens|parse) FILE", file=sys.stderr)
        return 2
    mode, path = argv[1], argv[2]
    with open(path, encoding="utf-8") as f:
        src = f.read()
    try:
        tokens = tokenize(src)
        if mode == "tokens":
            for t in tokens:
                print(f"{t.line} {t.kind} {t.text}".rstrip())
        else:
            print(sexp(parse(tokens)))
    except MiniCError as e:
        print(e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
