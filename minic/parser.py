"""TH1, part 2: the parser (SPEC.md, section 2).

Recursive descent: one method for each grammar rule. Each method reads the
tokens of its rule and returns a piece of the tree.

A tree node is a list whose first item is its label, for example
["+", "1", "2"], which sexp.py prints as (+ 1 2).
"""
from .errors import MiniCError
from .lexer import Token

TYPES = ["INT", "BOOL", "VOID"]


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ----- helpers -----

    def peek(self, ahead=0):
        """Look at a token without taking it (EOF at the end)."""
        index = min(self.pos + ahead, len(self.tokens) - 1)
        return self.tokens[index]

    def next_kind(self):
        """The kind of the next token, e.g. "ID" or "SEMI"."""
        return self.peek().kind

    def take(self):
        """Take the next token and move on."""
        token = self.peek()
        self.pos += 1
        return token

    def expect(self, kind):
        """The next token must be `kind`; take it, or stop with an error."""
        if self.next_kind() != kind:
            self.error("expected " + kind)
        return self.take()

    def error(self, message):
        token = self.peek()
        if token.kind == "EOF":
            found = "end of input"
        else:
            found = repr(token.text)
        raise MiniCError(token.line, message + ", found " + found)

    # ----- program, functions -----

    def program(self):
        """program = { function } EOF ;"""
        node = ["program"]
        while self.next_kind() != "EOF":
            node.append(self.function())
        return node

    def function(self):
        """function = type ID "(" [ params ] ")" block ;"""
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
        """params = param { "," param } ;"""
        result = [self.param()]
        while self.next_kind() == "COMMA":
            self.take()
            result.append(self.param())
        return result

    def param(self):
        """param = type ID ;"""
        param_type = self.type()
        name = self.expect("ID").text
        return ["param", param_type, name]

    def type(self):
        """type = "int" | "bool" | "void" ;"""
        if self.next_kind() not in TYPES:
            self.error("expected a type")
        return self.take().text

    # ----- statements -----

    def block(self):
        """block = "{" { statement } "}" ;"""
        self.expect("LBRACE")
        node = ["block"]
        while self.next_kind() != "RBRACE" and self.next_kind() != "EOF":
            node.append(self.statement())
        self.expect("RBRACE")
        return node

    def statement(self):
        """Choose the kind of statement by looking at its first token."""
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
        # otherwise: expr ";"
        value = self.expr()
        self.expect("SEMI")
        return ["expr", value]

    def vardecl(self):
        """vardecl = type ID [ "=" expr ] ";" ;"""
        var_type = self.type()
        name = self.expect("ID").text
        node = ["var", var_type, name]
        if self.next_kind() == "ASSIGN":
            self.take()
            node.append(self.expr())
        self.expect("SEMI")
        return node

    def if_statement(self):
        """"if" "(" expr ")" statement [ "else" statement ]

        The innermost if checks for "else" first, so an else always
        belongs to the nearest if (the dangling-else rule)."""
        self.expect("IF")
        self.expect("LPAREN")
        condition = self.expr()
        self.expect("RPAREN")
        node = ["if", condition, self.statement()]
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

    # ----- expressions, from lowest to highest precedence -----
    # Each level calls the next (higher) level for its operands,
    # so higher-precedence operators end up deeper in the tree.

    def expr(self):
        """expr = ID "=" expr | or ;"""
        # Assignment: an ID followed by "=" (look two tokens ahead).
        if self.next_kind() == "ID" and self.peek(1).kind == "ASSIGN":
            name = self.take().text
            self.take()                    # the "="
            value = self.expr()            # calling expr again: a = b = c is a = (b = c)
            return ["=", name, value]
        return self.or_expr()

    def or_expr(self):
        """or = and { "||" and } ;"""
        left = self.and_expr()
        while self.next_kind() == "OR":
            op = self.take().text
            right = self.and_expr()
            left = [op, left, right]       # grow on the left: left-associative
        return left

    def and_expr(self):
        """and = equality { "&&" equality } ;"""
        left = self.equality()
        while self.next_kind() == "AND":
            op = self.take().text
            right = self.equality()
            left = [op, left, right]
        return left

    def equality(self):
        """equality = relational { ( "==" | "!=" ) relational } ;"""
        left = self.relational()
        while self.next_kind() in ["EQ", "NE"]:
            op = self.take().text
            right = self.relational()
            left = [op, left, right]
        return left

    def relational(self):
        """relational = additive { ( "<" | "<=" | ">" | ">=" ) additive } ;"""
        left = self.additive()
        while self.next_kind() in ["LT", "LE", "GT", "GE"]:
            op = self.take().text
            right = self.additive()
            left = [op, left, right]
        return left

    def additive(self):
        """additive = term { ( "+" | "-" ) term } ;"""
        left = self.term()
        while self.next_kind() in ["PLUS", "MINUS"]:
            op = self.take().text
            right = self.term()
            left = [op, left, right]
        return left

    def term(self):
        """term = unary { ( "*" | "/" | "%" ) unary } ;"""
        left = self.unary()
        while self.next_kind() in ["STAR", "SLASH", "PERCENT"]:
            op = self.take().text
            right = self.unary()
            left = [op, left, right]
        return left

    def unary(self):
        """unary = ( "-" | "!" ) unary | primary ;"""
        if self.next_kind() == "MINUS":
            self.take()
            return ["neg", self.unary()]
        if self.next_kind() == "NOT":
            self.take()
            return ["!", self.unary()]
        return self.primary()

    def primary(self):
        """primary = NUM | true | false | ID | call | "(" expr ")" ;"""
        kind = self.next_kind()
        if kind == "NUM" or kind == "TRUE" or kind == "FALSE":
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
            return inside                  # brackets do not appear in the tree
        self.error("expected an expression")

    def call(self, name):
        """name "(" [ expr { "," expr } ] ")" , the name is already taken."""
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
