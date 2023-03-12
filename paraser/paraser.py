from paraser import *


class Paraser:
    look:Token
    def __init__(self,lex : Lexer):
        self.lex = lex
