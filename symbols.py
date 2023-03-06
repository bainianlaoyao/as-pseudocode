from typing import List, DefaultDict
from collections import defaultdict
import lexer.Lexer as Lexer

class Env:
    table : List[DefaultDict] = []

    def put(w, i ):
        Env.table[-1][w] = i
    def get(w):
        for index in range(1,len(Env.table) + 1):
            found = Env.table[-index].get(w,None)
            if found != None:
                return found
        else:
            return None
        
    def push(env : defaultdict):
        Env.table.append(Env)
    def pop():
        Env.table.pop()

class Type(Lexer.Word):
    width = 0
    _Integer = None
    _Real = None
    _Char = None
    _Boolean = None
    _String = None

    def __init__(self, lexeme : str, tag : int,w:int):
        super().__init__(lexeme,tag)
        self.width = w
        
    def numeric(p):
        if p == Type.Char or p == Type.Integer or p == Type.Real:
            return True
        return False

    def max(p1,p2):
        if not Type.numeric(p1) or not Type.numeric(p2):
            return None
        if p1 == Type.Real or p2 == Type.Real:
            return Type.Real
        elif p1 == Type.Integer or p2 == Type.Integer:
            return Type.Integer
        else:
            return Type.Char
    @static_property
    def Integer(cls):
        if cls._Integer is None:
            cls._Integer = Type('INTEGER',Tag.INTEGER,4)
        return cls._Integer
    
    @static_property
    def Real(cls):
        if cls._Real is None:
            cls._Real = Type('REAL',Tag.REAL,8)
        return cls._Real
    
    @static_property
    def Char(cls):
        if cls._Char is None:
            cls._Char = Type('CHAR',Tag.CHAR,1)
        return cls._Char
    
    @static_property
    def String(cls):
        if cls._String is None:
            cls._String = Type('STRING',Tag.STRING,0)
        return cls._String
    
    @static_property
    def Boolean(cls):
        if cls._Boolean is None:
            cls._Boolean = Type('BOOLEAN',Tag.BOOLEAN)
        return cls._Boolean
class Array(Type):
    of = None
    size = None
    def __init__(self, sz : int,p : Type):
        super().__init__('[]' , Tag.ARRAY,sz)
        self.size = sz
        self.of = p
    def to_string(self):
        return '[' + str(self.size) + ']' + self.of.to_string()
    

    
    
    
# if __name__ == '__main__':
#     a = Type('a',1,2)
#     print(a.lexeme)
#     print(Type.Integer.lexeme)