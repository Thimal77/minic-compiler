class MiniCError(Exception):
    """A lexical or syntax error at a given line.

    Raise it as MiniCError(line, "message"); __main__ prints it as
    "error: line N: message" and exits with status 1.
    """

    def __init__(self, line, message):
        super().__init__(f"error: line {line}: {message}")
        self.line = line
        self.message = message
