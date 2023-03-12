from inner import *
from lexer import *
from Env import *


class Paraser:
    look:Token #向前看符号
    env : Env #符号表
    used : int #用于变量声明的存储位置
    lex : Lexer ##词法分析器
    def __init__(self,lex : Lexer):
        self.lex = lex
        
    def move(self):
        self.look = self.lex.scan()
        self.move()
    def error(self,msg : str):
        print(f"neer the line {self.lex.line}. Error message: {msg}")
        raise Exception()
    
    def match(self,tag : int):
        if self.look.tag == tag:
            self.move()
        else:
            self.error("syntax error")

    #大的要来力
    def program(self):
        s : Stmt = self.block()
        begin = s.newLabel()
        after = s.newLabel()

        s.emitLabel(begin)
        s.gen(begin,after)
        s.emitLabel(after)

    def block(self):
        self.match("START")

        self.env.push()
        s = self.stmts()

        self.match("END")
        self.env.pop()
        return s
    
    def stmts(self):
        if self.look.tag == 'END':
            return Stmt.Null
        else:
            return Seq(self.stmt(),self.stmts())
    
    def stmt(self):
        

