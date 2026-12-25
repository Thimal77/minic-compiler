"""TH1, part 2: the parser (SPEC.md, section 2).

Takes the list of tokens and builds a tree.
Each grammar rule in SPEC.md has its own function here (recursive descent).
A function reads the tokens of its rule and gives back a part of the tree.

A tree part is a list, with its name first:
["+", "1", "2"] is printed as (+ 1 2) by sexp.py.
"""
from .errors import MiniCError
from .lexer import Token

TYPES = ["INT", "BOOL", "VOID"]


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0          # which token we are at

    # ----- helpers -----

    def peek(self, ahead=0):
        """Look at a token, but do not take it. Past the end, give EOF."""
        index = self.pos + ahead
        if index >= len(self.tokens):
            index = len(self.tokens) - 1      # the last token in the list is EOF
        return self.tokens[index]

    def next_kind(self):
        """What type the next token is, like "ID" or "SEMI"."""
        return self.peek().kind

    def take(self):
        """Take the next token and move forward."""
        token = self.peek()
        self.pos += 1
        return token

    def expect(self, kind):
        """The next token MUST be this type. If it is, take it. If not, error."""
        if self.next_kind() != kind:
            self.error("expected " + kind)
        return self.take()

    def error(self, message):
        """Stop with an error, on the line of the token we are looking at."""
        token = self.peek()
        found = repr(token.text)
        if token.kind == "EOF":
            found = "end of input"
        raise MiniCError(token.line, message + ", found " + found)

    # ----- program and functions -----

    def program(self):
        """program = { function } EOF"""
        node = ["program"]
        while self.next_kind() != "EOF":
            node.append(self.function())
        return node

    def function(self):
        """function = type ID "(" [ params ] ")" block"""
        return_type = self.type()
        name = self.expect("ID").text
        self.expect("LPAREN")
        params = ["params"]
        if self.next_kind() != "RPAREN":
            params = params + self.params()
        self.expect("RPAREN")
        body = self.block()
        return ["func", return_type, name, params, body]

    def params(self):
        """params = param { "," param }"""
        result = [self.param()]
        while self.next_kind() == "COMMA":
            self.take()
            result.append(self.param())
        return result

    def param(self):
        """param = type ID"""
        param_type = self.type()
        name = self.expect("ID").text
        return ["param", param_type, name]

    def type(self):
        """type = "int" | "bool" | "void\""""
        if self.next_kind() not in TYPES:
            self.error("expected a type")
        return self.take().text

    # ----- statements -----

    def block(self):
        """block = "{" { statement } "}\""""
        self.expect("LBRACE")
        node = ["block"]
        while self.next_kind() != "RBRACE" and self.next_kind() != "EOF":
            node.append(self.statement())
        self.expect("RBRACE")
        return node

    def statement(self):
        """Look at the first token to decide which statement this is."""
        kind = self.next_kind()
        if kind in TYPES:
            return self.vardecl()
        if kind == "IF":
            return self.if_statement()
        if kind == "WHILE":
            return self.while_statement()
        if kind == "RETURN":
            return self.return_statement()
        if kind == "PRINT":
            return self.print_statement()
        if kind == "LBRACE":
            return self.block()
        # none of the above, so it must be an expression and a ";"
        value = self.expr()
        self.expect("SEMI")
        return ["expr", value]

    def vardecl(self):
        """vardecl = type ID [ "=" expr ] ";\""""
        var_type = self.type()
        name = self.expect("ID").text
        node = ["var", var_type, name]
        if self.next_kind() == "ASSIGN":
            self.take()
            node.append(self.expr())
        self.expect("SEMI")
        return node

    def if_statement(self):
        """"if" "(" expr ")" statement [ "else" statement ]"""
        self.expect("IF")
        self.expect("LPAREN")
        condition = self.expr()
        self.expect("RPAREN")
        node = ["if", condition, self.statement()]
        # The inner if checks for "else" before the outer if can,
        # so an else always goes to the nearest if.
        if self.next_kind() == "ELSE":
            self.take()
            node.append(self.statement())
        return node

    def while_statement(self):
        """"while" "(" expr ")" statement"""
        self.expect("WHILE")
        self.expect("LPAREN")
        condition = self.expr()
        self.expect("RPAREN")
        return ["while", condition, self.statement()]

    def return_statement(self):
        """"return" [ expr ] ";\""""
        self.expect("RETURN")
        node = ["return"]
        if self.next_kind() != "SEMI":
            node.append(self.expr())
        self.expect("SEMI")
        return node

    def print_statement(self):
        """"print" "(" expr ")" ";\""""
        self.expect("PRINT")
        self.expect("LPAREN")
        value = self.expr()
        self.expect("RPAREN")
        self.expect("SEMI")
        return ["print", value]

    # ----- expressions -----
    # Order: = first, then ||, &&, == !=, < <= > >=, + -, * / %, and - ! last.
    # Each function calls the next one for its parts.
    # So * is handled deeper than +, and ends up lower in the tree (done first).

    def expr(self):
        """expr = ID "=" expr | or"""
        # It is an assignment if we see a name and then "=" (look 2 tokens ahead).
        if self.next_kind() == "ID" and self.peek(1).kind == "ASSIGN":
            name = self.take().text
            self.take()                    # the "="
            value = self.expr()            # call expr again: a = b = c means a = (b = c)
            return ["=", name, value]
        return self.or_expr()

    def or_expr(self):
        """or = and { "||" and }"""
        left = self.and_expr()
        while self.next_kind() == "OR":
            op = self.take().text
            right = self.and_expr()
            left = [op, left, right]       # left side first: a || b || c means (a || b) || c
        return left

    def and_expr(self):
        """and = equality { "&&" equality }"""
        left = self.equality()
        while self.next_kind() == "AND":
            op = self.take().text
            right = self.equality()
            left = [op, left, right]
        return left

    def equality(self):
        """equality = relational { ( "==" | "!=" ) relational }"""
        left = self.relational()
        while self.next_kind() in ["EQ", "NE"]:
            op = self.take().text
            right = self.relational()
            left = [op, left, right]
        return left

    def relational(self):
        """relational = additive { ( "<" | "<=" | ">" | ">=" ) additive }"""
        left = self.additive()
        while self.next_kind() in ["LT", "LE", "GT", "GE"]:
            op = self.take().text
            right = self.additive()
            left = [op, left, right]
        return left

    def additive(self):
        """additive = term { ( "+" | "-" ) term }"""
        left = self.term()
        while self.next_kind() in ["PLUS", "MINUS"]:
            op = self.take().text
            right = self.term()
            left = [op, left, right]
        return left

    def term(self):
        """term = unary { ( "*" | "/" | "%" ) unary }"""
        left = self.unary()
        while self.next_kind() in ["STAR", "SLASH", "PERCENT"]:
            op = self.take().text
            right = self.unary()
            left = [op, left, right]
        return left

    def unary(self):
        """unary = ( "-" | "!" ) unary | primary"""
        if self.next_kind() == "MINUS":
            self.take()
            return ["neg", self.unary()]
        if self.next_kind() == "NOT":
            self.take()
            return ["!", self.unary()]
        return self.primary()

    def primary(self):
        """primary = NUM | "true" | "false" | ID | call | "(" expr ")\""""
        kind = self.next_kind()
        if kind in ["NUM", "TRUE", "FALSE"]:
            return self.take().text
        if kind == "ID":
            name = self.take().text
            if self.next_kind() == "LPAREN":
                return self.call(name)
            return name
        if kind == "LPAREN":
            self.take()
            inside = self.expr()
            self.expect("RPAREN")
            return inside                  # the brackets themselves are not put in the tree
        self.error("expected an expression")

    def call(self, name):
        """call = ID "(" [ expr { "," expr } ] ")"   (the name was already taken)"""
        self.expect("LPAREN")
        node = ["call", name]
        if self.next_kind() != "RPAREN":
            node.append(self.expr())
            while self.next_kind() == "COMMA":
                self.take()
                node.append(self.expr())
        self.expect("RPAREN")
        return node


def parse(tokens: list[Token]):
    return Parser(tokens).program()
