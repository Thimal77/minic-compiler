# AI-written version (TH1, Part C)

This folder holds a second MiniC lexer and parser, written by an AI assistant
(Claude, Anthropic) from `SPEC.md`. It does not use any code from `minic/`.

## How to run

From the `minic-starter` folder (the one that contains `ai/`):

```
python -m ai tokens FILE.mc
python -m ai parse  FILE.mc
python tests/run_tests.py --cmd "python -m ai" tests/cases tests/mine
```

Python 3.9 or later; nothing to install.

## Files

- `lexer.py`: one combined regular expression; operators are listed longest first (maximal munch).
- `parser.py`: recursive descent for statements, precedence climbing (a precedence table) for binary operators.
- `__main__.py`: the command line from SPEC.md, section 3.

## Changes made after generation

None. The code ran with the test harness as generated.
