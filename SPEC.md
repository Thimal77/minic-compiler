# MiniC: the course language

CO5040 / CO521 Compilers, 2026/27. Version 1.0, 8 December 2026.

MiniC is a small, C-like, statically typed language. You will build its translator stage by stage across the five take-homes:

| Take-home | You build |
|---|---|
| TH1 | Lexer and parser (this specification, sections 1–4) |
| TH2 | Type checker and IR generator |
| TH3 | An analysis on your IR |
| TH4 | Optimisation passes |
| TH5 | Bytecode and a virtual machine |

A complete example:

```c
// Sum of 1..n, and a test of it
int sum(int n) {
    int total = 0;
    while (n > 0) {
        total = total + n;
        n = n - 1;
    }
    return total;
}

void main() {
    print(sum(10));      /* prints 55 */
    bool big = sum(10) > 50;
    if (big) print(1); else print(0);
}
```

---

## 1. Lexical structure

The input is ASCII text. Lines are numbered from 1; each newline character (`\n`) starts a new line. A token's line is the line on which its first character appears.

**Skipped, producing no token**

- Whitespace: space, tab (`\t`), carriage return (`\r`) and newline (`\n`).
- Line comments: `//` up to (not including) the end of the line, or the end of the file.
- Block comments: `/*` up to and including the first `*/`. Block comments do **not** nest: in `/* a /* b */ c */`, the comment ends after `b */`, and `c */` is then read as code. A block comment may span lines; count its newlines. A `/*` with no closing `*/` is an error.

**Tokens**

| Token | Lexeme |
|---|---|
| `INT` `BOOL` `VOID` | `int` `bool` `void` |
| `IF` `ELSE` `WHILE` `RETURN` `PRINT` | `if` `else` `while` `return` `print` |
| `TRUE` `FALSE` | `true` `false` |
| `ID` | a letter or `_`, then any letters, digits or `_` (`[A-Za-z_][A-Za-z0-9_]*`), that is not a keyword |
| `NUM` | one or more decimal digits (`[0-9]+`) |
| `PLUS` `MINUS` `STAR` `SLASH` `PERCENT` | `+` `-` `*` `/` `%` |
| `LT` `LE` `GT` `GE` `EQ` `NE` | `<` `<=` `>` `>=` `==` `!=` |
| `AND` `OR` `NOT` | `&&` `\|\|` `!` |
| `ASSIGN` | `=` |
| `LPAREN` `RPAREN` `LBRACE` `RBRACE` | `(` `)` `{` `}` |
| `SEMI` `COMMA` | `;` `,` |
| `EOF` | end of input (always the last token; its lexeme is empty) |

**Two rules decide every split**

1. **Maximal munch.** At each point, take the longest lexeme that matches any token. So `<=` is one `LE`, `iffy` is one `ID`, and `x---y` is `x - - - y` (MiniC has no `--`).
2. **Priority.** If a keyword and `ID` match the same lexeme, it is the keyword. So `if` is `IF`, while `iffy` and `if2` are `ID`.

Keywords are case-sensitive: `While` is an `ID`.

**Lexical errors**

- A character that cannot start any token (for example `@`, `#`, `$`, or a lone `&` or `|`).
- An unterminated block comment. Report the line on which the `/*` starts.

---

## 2. Syntax

In this grammar, `{ X }` means zero or more X, `[ X ]` means an optional X, and quoted strings are tokens.

```
program     = { function } EOF ;
function    = type ID "(" [ params ] ")" block ;
params      = param { "," param } ;
param       = type ID ;
type        = "int" | "bool" | "void" ;

block       = "{" { statement } "}" ;
statement   = vardecl
            | "if" "(" expr ")" statement [ "else" statement ]
            | "while" "(" expr ")" statement
            | "return" [ expr ] ";"
            | "print" "(" expr ")" ";"
            | block
            | expr ";" ;
vardecl     = type ID [ "=" expr ] ";" ;

expr        = ID "=" expr          (* assignment *)
            | or ;
or          = and { "||" and } ;
and         = equality { "&&" equality } ;
equality    = relational { ( "==" | "!=" ) relational } ;
relational  = additive { ( "<" | "<=" | ">" | ">=" ) additive } ;
additive    = term { ( "+" | "-" ) term } ;
term        = unary { ( "*" | "/" | "%" ) unary } ;
unary       = ( "-" | "!" ) unary | primary ;
primary     = NUM | "true" | "false"
            | ID
            | ID "(" [ expr { "," expr } ] ")"      (* call *)
            | "(" expr ")" ;
```

**What the grammar settles**

- **Precedence**, lowest to highest: assignment; `||`; `&&`; `==` `!=`; `<` `<=` `>` `>=`; `+` `-`; `*` `/` `%`; unary `-` and `!`.
- **Associativity**: all binary operators are left-associative (`a - b - c` is `(a - b) - c`). Assignment is right-associative (`a = b = c` is `a = (b = c)`).
- **Dangling else**: an `else` belongs to the nearest `if` that has no `else` yet.
- **Assignment** is recognised by looking two tokens ahead: an `ID` followed by `=` (`ASSIGN`, not `EQ`).
- Comparisons chain syntactically: `a < b < c` parses as `(a < b) < c`. The type checker in TH2 will reject it.

The parser does not check types or names. `void x = true + 1;` is syntactically fine; TH2 rejects it.

---

## 3. What your program must print

Your translator is run from the command line as

```
<your command> tokens FILE.mc
<your command> parse FILE.mc
```

For the Python starter, `<your command>` is `python3 -m minic`. Other languages: see `BRIEF.md`.

### 3.1 `tokens`

One line per token, including `EOF`: the line number, the token kind and the lexeme, separated by single spaces.

```
1 INT int
1 ID total
1 ASSIGN =
1 NUM 0
1 SEMI ;
2 EOF
```

The `EOF` line has no lexeme. Its line number is the line the input ends on (the number of newlines in the file, plus 1).

### 3.2 `parse`

The abstract syntax tree as an S-expression:

| Construct | Printed as |
|---|---|
| program | `(program F1 F2 …)` |
| function | `(func TYPE NAME (params (param TYPE NAME) …) BLOCK)` |
| block | `(block S1 S2 …)` |
| variable declaration | `(var TYPE NAME)` or `(var TYPE NAME EXPR)` |
| if | `(if COND THEN)` or `(if COND THEN ELSE)` |
| while | `(while COND BODY)` |
| return | `(return)` or `(return EXPR)` |
| print | `(print EXPR)` |
| expression statement | `(expr EXPR)` |
| assignment | `(= NAME EXPR)` |
| binary operator | `(OP LEFT RIGHT)`, OP being the lexeme: `+` `-` `*` `/` `%` `<` `<=` `>` `>=` `==` `!=` `&&` `\|\|` |
| unary minus, not | `(neg EXPR)`, `(! EXPR)` |
| call | `(call NAME ARG1 ARG2 …)` |
| number, `true`, `false`, name | the lexeme itself: `42`, `true`, `x` |

Parentheses in the source do not appear in the tree: `(1 + 2) * 3` prints as `(* (+ 1 2) 3)`.

Spacing and line breaks are free: the test harness collapses all whitespace before comparing. This is valid output for the example `int f() { return 1 + 2 * 3; }`:

```
(program
  (func int f (params)
    (block
      (return (+ 1 (* 2 3))))))
```

### 3.3 Errors

On the first lexical or syntax error, print one line and exit with status 1:

```
error: line N: MESSAGE
```

N is the line of the offending character or token (for an unterminated comment, the line of the `/*`; for an unexpected end of input, the line of `EOF`). The message is yours; the tests check only `error: line N`. A program with no error exits with status 0.

---

## 4. Hard cases worth a test

Your test suite should cover at least these. Each one has caught a real lexer or parser.

- `iffy>=10`, `if2`, `While` (maximal munch and priority)
- `<` vs `<=`, `=` vs `==`, `!` vs `!=`; a lone `&` or `|`
- A line comment on the last line with no newline after it
- A block comment spanning lines (are the line numbers after it still right?); `/* a /* b */`; an unterminated `/*`
- `x---y`, `- -x`, `!!b`
- `1 + 2 * 3`, `a - b - c`, `a = b = c`, `a == b == c`
- The dangling else: `if (a) if (b) x = 1; else x = 2;`
- Calls with zero, one and several arguments; a call as an argument
- An empty file; an empty function body; an empty block `{}`
- Missing `;`, missing `)`, an extra `}`, an `else` with no `if`, end of input inside a block

---

## 5. Looking ahead (not needed for TH1)

**Types** (TH2): `int` (32-bit signed), `bool`, and `void` for functions that return nothing. Variables must be declared before use, with lexical (block) scope. Arithmetic needs `int`; `&&`, `||` and `!` need `bool`; `==` and `!=` need two operands of the same type; conditions must be `bool`. `print` takes an `int` or a `bool`. A program needs a function `void main()`.

**Semantics** (TH5): call by value, `&&` and `||` short-circuit, integer division truncates towards zero, and division by zero is a run-time error.
