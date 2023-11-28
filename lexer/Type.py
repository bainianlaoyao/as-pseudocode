from typing import List, DefaultDict
from collections import defaultdict

from lexer.Token import *
class Type(Word):
    width : int = 0
    _Integer = None
    _Real = None
    _Char = None
    _Boolean = None
    _String = None
    
    def __eq__(self, other):
        if isinstance(other, Type):
            if self.lexeme == other.lexeme:
                return True
            elif self.lexeme in ["INTEGER","REAL"] and other.lexeme in ["INTEGER","REAL"]:
                return True
            else:
                return False
        return False
    def __init__(self, lexeme : str, tag : int,w:int):
        super().__init__(lexeme,tag)
        self.width = w
        
    def numeric(p):
        if p == Type.Integer or p == Type.Real:
            return True
        return False
    def is_pointer(p):
        if p is Type.Integer_p or p is Type.Char_p or p is Type.Real_p or p is Type.String_p or p is Type.Boolean_p:
            return True
        else:
            return False
    def to_pointer(p):
        match p:
            case Type.Integer:
                return Type.Integer_p
            case Type.Real:
                return Type.Real_p
            case Type.Char:
                return Type.Char_p
            case Type.String:
                return Type.String_p
            case Type.Boolean:
                return Type.Boolean_p
            case _:
                return None
    def assigh(self):
        return 0
    def max(tok,p1,p2):
        if tok.tag == '&':
            if p1 == p2 == Type.String:
                return Type.String
        if (not Type.numeric(p1)) or (not Type.numeric(p2)):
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
            cls._Integer = Type('INTEGER',Tag.BASIC,1)
        return cls._Integer
    
    @static_property
    def Real(cls):
        if cls._Real is None:
            cls._Real = Type('REAL',Tag.BASIC,1)
        return cls._Real
    
    @static_property
    def Char(cls):
        if cls._Char is None:
            cls._Char = Type('CHAR',Tag.BASIC,1)
        return cls._Char
    
    @static_property
    def String(cls):
        if cls._String is None:
            cls._String = Type('STRING',Tag.BASIC,1)
        return cls._String
    
    @static_property
    def Boolean(cls):
        if cls._Boolean is None:
            cls._Boolean = Type('BOOLEAN',Tag.BASIC,1)
        return cls._Boolean
    
    @static_property
    def Integer_p(cls):
        if getattr(cls, "_Integer_p", None) is None:
            setattr(cls, "_Integer_p", Type("INTEGER", Tag.BASIC, 1))
        return getattr(cls, "_Integer_p")

    @static_property
    def Real_p(cls):
        if getattr(cls, "_Real_p", None) is None:
            setattr(cls, "_Real_p", Type("REAL", Tag.BASIC, 1))
        return getattr(cls, "_Real_p")

    @static_property
    def Char_p(cls):
        if getattr(cls, "_Char_p", None) is None:
            setattr(cls, "_Char_p", Type("CHAR", Tag.BASIC, 1))
        return getattr(cls, "_Char_p")

    @static_property
    def String_p(cls):
        if getattr(cls, "_String_p", None) is None:
            setattr(cls, "_String_p", Type("STRING", Tag.BASIC, 1))
        return getattr(cls, "_String_p")

    @static_property
    def Boolean_p(cls):
        if getattr(cls, "_Boolean_p", None) is None:
            setattr(cls, "_Boolean_p", Type("BOOLEAN", Tag.BASIC, 1))
        return getattr(cls, "_Boolean_p")
# class Pointer(Type):
    
class Array(Type):
    of = None
    size = None
    def __init__(self, sz : int,lower : list,shape : list,p : Type):
        super().__init__('[]' , Tag.ARRAY,sz)
        self.size = sz
        self.lower = lower
        self.shape = shape
        self.of = p
    def to_string(self):
        return '[' + str(self.size) + ']' + self.of.to_string()
    def assigh(self):
        return [self.of.assigh() for i in range(self.size)]
    
class Struct(Type):
    def __init__(self,name : Word, dic : dict):
        super().__init__(name.lexeme,Tag.STRUCT,len(dic))
        self.dic = dic
    def get(self,name : Word):
        return self.dic.get(name.lexeme, None)
    def assigh(self):
        x = [i.type.assigh() for i in self.dic.values()]
        return x
    
    
if __name__ == '__main__':
    a = Type('a',1,2)
    print(a.lexeme)
    print(Type.max(Type.Integer,Type.Char).lexeme)