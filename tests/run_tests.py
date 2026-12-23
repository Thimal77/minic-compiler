#!/usr/bin/env python3
"""MiniC test harness (TH1).

Runs your translator on every test case and compares its output with the expected output.

    python3 tests/run_tests.py                      # Python starter: python3 -m minic
    python3 tests/run_tests.py --cmd "java -jar minic.jar"
    python3 tests/run_tests.py --cmd "./minic" tests/mine

A test case is NAME.mc plus one or both of:
    NAME.tokens   expected output of `<cmd> tokens NAME.mc`
    NAME.ast      expected output of `<cmd> parse NAME.mc`
An expected file that starts with "error: line N" means: the program must exit
with status 1 and print a first line starting with "error: line N".

Token output is compared line by line. AST output is compared after collapsing
whitespace, so pretty-printing is up to you.
"""
import argparse
import difflib
import pathlib
import re
import shlex
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent


def norm_tokens(text):
    return [line.rstrip() for line in text.splitlines() if line.strip()]


def norm_ast(text):
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"\(\s+", "(", text)
    return re.sub(r"\s+\)", ")", text)


def run_case(cmd, mode, src, expected_text):
    try:
        proc = subprocess.run(cmd + [mode, str(src)], capture_output=True, text=True, timeout=10)
    except subprocess.TimeoutExpired:
        return False, "timed out after 10 seconds (an infinite loop?)"
    except FileNotFoundError as e:
        return False, f"could not run the command: {e}"
    out = proc.stdout + proc.stderr
    expected = expected_text.strip()
    if expected.startswith("error:"):
        want = expected.splitlines()[0].strip()
        lines = [line.strip() for line in out.splitlines() if line.strip()]
        first = lines[0] if lines else ""
        ok_line = first == want or first.startswith(want + ":") or first.startswith(want + " ")
        if proc.returncode == 1 and ok_line:
            return True, ""
        return False, f"expected exit status 1 and a line starting {want!r}; got status {proc.returncode} and {first!r}"
    if proc.returncode != 0:
        first = out.strip().splitlines()[0] if out.strip() else ""
        return False, f"exit status {proc.returncode}: {first}"
    if mode == "tokens":
        got, want = norm_tokens(proc.stdout), norm_tokens(expected)
        if got == want:
            return True, ""
        diff = difflib.unified_diff(want, got, "expected", "yours", lineterm="", n=1)
        return False, "\n".join(list(diff)[:20])
    got, want = norm_ast(proc.stdout), norm_ast(expected)
    if got == want:
        return True, ""
    at = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
    lo = max(0, at - 40)
    return False, f"first difference at character {at}:\n  expected ...{want[lo:at + 40]}\n  yours    ...{got[lo:at + 40]}"


def main():
    ap = argparse.ArgumentParser(description="Run the MiniC test cases.")
    ap.add_argument("--cmd", default=f"{sys.executable} -m minic",
                    help='command that runs your translator (default: "python3 -m minic")')
    ap.add_argument("dirs", nargs="*", default=[str(HERE / "cases")],
                    help="folders holding test cases (default: tests/cases)")
    ap.add_argument("-v", "--verbose", action="store_true", help="list passing tests too")
    args = ap.parse_args()
    cmd = shlex.split(args.cmd)

    passed = failed = 0
    for d in args.dirs:
        for src in sorted(pathlib.Path(d).glob("*.mc")):
            for mode, ext in (("tokens", ".tokens"), ("parse", ".ast")):
                exp = src.with_suffix(ext)
                if not exp.exists():
                    continue
                ok, why = run_case(cmd, mode, src, exp.read_text(encoding="utf-8"))
                name = f"{src.name} [{mode}]"
                if ok:
                    passed += 1
                    if args.verbose:
                        print(f"PASS  {name}")
                else:
                    failed += 1
                    print(f"FAIL  {name}")
                    for line in why.splitlines():
                        print(f"      {line}")
    total = passed + failed
    print(f"\n{passed} of {total} passed" + (f", {failed} failed" if failed else ""))
    if total == 0:
        print("No test cases found. Each NAME.mc needs a NAME.tokens or NAME.ast beside it.")
    return 1 if failed or total == 0 else 0


if __name__ == "__main__":
    sys.exit(main())
