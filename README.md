# MiniC starter kit (TH1)

CO5040 / CO521 Compilers, 2026/27.

- `BRIEF.md`: what to do for Take-home 1, how it is marked, and which language to use.
- `SPEC.md`: the MiniC language, and exactly what your program must print.
- `minic/`: the Python skeleton. You write `lexer.py` and `parser.py`.
- `tests/run_tests.py`: the test harness. `tests/cases/` has eight samples; your tests go in `tests/mine/`.

```
python3 -m minic tokens tests/cases/lex_scan.mc
python3 -m minic parse  tests/cases/parse_precedence.mc
python3 tests/run_tests.py tests/cases tests/mine
```

Python 3.9 or later; nothing to install.
