# Take-home 1: a lexer and parser for MiniC

CO5040 / CO521 Compilers, Stage 1: from text to structure.
Released Wed 9 December 2026. **Due Sun 20 December 2026, 23.59**, on FEeLS.
Defend it in class on **Mon 28 December** (Consolidation 1, after the Christmas break).

## What you will learn

- To turn a written specification into tests before you write code.
- To build a lexer (Lecture 2) and a recursive-descent parser (Lecture 3) for a real, if small, language.
- To judge code you did not write, including code from an AI, by testing it against a specification.

The aim is to understand how translation works, not to become a compiler engineer. Keep the code simple and readable; correctness on the hard cases matters more than speed or features.

## The task

Read `SPEC.md` first. It defines MiniC's tokens (section 1), its grammar (section 2), exactly what your program must print (section 3), and a list of hard cases (section 4).

### Part A. Tests first

Write your test suite **before** you write any lexer or parser code. The tests are your specification: if a behaviour is not tested, you do not know whether your program has it.

- At least **15 lexer tests** (`NAME.mc` + `NAME.tokens`) and **15 parser tests** (`NAME.mc` + `NAME.ast`), including error cases. Put them in `tests/mine/`.
- Cover every hard case in `SPEC.md`, section 4.
- Work out each expected output **by hand**, from the specification. Do not generate it by running your program, or the test proves nothing.
- If you use git (recommended), make your first commit the tests alone.

Run them with `python3 tests/run_tests.py tests/cases tests/mine`. Eight sample cases are in `tests/cases/`.

### Part B. By hand

Write the lexer and the parser yourself, in `minic/lexer.py` and `minic/parser.py`.

- The lexer follows the two rules from Lecture 2: maximal munch, then keyword priority. It counts lines.
- The parser is recursive descent, one function per grammar rule, as in Lecture 3 and Reading 2. Handle precedence and associativity in the shape of the grammar.
- On the first error, raise `MiniCError(line, message)`; `__main__.py` prints it as `error: line N: message`.

"By hand" means you write the code. You may use the Stage 1 tutor to understand ideas, and you may look things up, but no AI-written code goes into this version.

### Part C. With AI

Now have an AI assistant (any you like) write a **second** lexer and parser from `SPEC.md`, in a separate folder, `ai/`.

- Give it the specification; keep a record of your prompts and its answers (a link or an export).
- Make it run with the test harness. Beyond that, **do not fix it**: if you change anything, list every change in the report.
- Run your test suite on both versions and record the results.

### Part D. Compare (report, at most two pages)

1. **Results.** A table: how many of your tests each version passes, and which ones fail.
2. **Three differences that matter.** Hard cases where the two versions behave differently, or where both were wrong at first. For each: the input, what each version did, and why (which rule, which line of code).
3. **The AI's code.** What it got right, what it got wrong, and anything it did that you did not understand at first. What did you change, and why?
4. **Your tests.** Which test caught the most bugs? Which bug did no test catch until late, and what test would have caught it?
5. **AI disclosure.** Which tools you used, for what, in which parts. (Prompts and transcripts go in an appendix, which does not count towards the two pages.)

## What to submit

One zip file on FEeLS, named with your E-number (for example `E21123_TH1.zip`), holding:

```
minic/          your by-hand lexer and parser
ai/             the AI-written version (and how to run it)
tests/mine/     your test cases
report.pdf      at most two pages, plus the appendix
```

Your code will also be run on a **hidden test suite** with the same harness, so the command-line behaviour in `SPEC.md`, section 3, matters.

## How it is marked

The take-home is 4% of the course; Stage 1 is 10% in all (mastery check 3%, take-home 4%, defend quiz 2%, peer review 1%).

| Part | Weight | What earns the marks |
|---|---|---|
| A. Tests | 25 | Coverage of the specification and every hard case; expected outputs that are right |
| B. By-hand lexer and parser | 40 | Passing the hidden test suite; clear structure that follows the grammar |
| D. Report | 25 | Honest, specific comparison; real insight into the bugs and the hard cases |
| Code quality | 10 | Readable code, sensible names, no dead code |

**The defence.** On Monday 28 December you answer three short questions about **your own** code, on paper, without devices: trace it on a new input, explain a design choice or a part of the code, and say what you would change for a new feature. Your counted take-home mark is the take-home mark × (0.5 + 0.5 × defence score). If you understand everything you submit, you lose nothing.

**Peer review.** In the week after the deadline you review classmates' submissions on Moodle Workshop (1% of the course).

## Which language?

**Python is recommended**, and the starter kit is in Python. You may use another language if you prefer, under three conditions: your program follows the command line in `SPEC.md`, section 3; the harness runs it (`python3 tests/run_tests.py --cmd "YOUR COMMAND"`); and your `README` says how to build and run it.

The trade-offs, so you can choose with your eyes open:

| | Python (recommended) | Java, C#, Go or Rust | C or C++ |
|---|---|---|---|
| Code you write | Least | More | Most |
| Bugs caught before running | Few (add type hints) | Many: static types catch a lot | Some; memory bugs are your problem |
| Later take-homes (IR, optimisation, a VM) | Quickest to change | Fine | Slowest to change |
| Peer reviewers and TAs reading it | Everyone | Most | Most |
| Speed | Ample for this course | Faster | Fastest, and it does not matter here |

Whatever you choose, plan to keep it for all five take-homes: each one builds on the last. The defence questions are about your code, in your language.

## Getting started

```
unzip minic-starter.zip && cd minic-starter
python3 tests/run_tests.py          # all fail: nothing is written yet
```

Then, in this order: write tests in `tests/mine/`; write `tokenize()` until the lexer tests pass; after Monday's lecture, write the parser. Python 3.9 or later; nothing to install.

## Help

- Lecture 2 (lexing) and Lecture 3 (parsing), with their summary sheets on FEeLS.
- Reading 1 (Thain, chapter 3) and Reading 2 (Crafting Interpreters, chapter 6) on Perusall. Crafting Interpreters chapters 4 and 6 build a lexer and a parser by hand, step by step, in Java; the ideas carry over directly.
- The Stage 1 tutor prompt on FEeLS, for when you are stuck on an idea.
- Questions about the specification: post them on the course forum, so everyone gets the same answer.
