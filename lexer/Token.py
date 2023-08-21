from lexer.Tag import *
from env import *

class static_property:#用来在定义类属性为类的实例
    def __init__(self, getter):
        self.__getter = getter

    def __get__(self, obj, objtype):
        return self.__getter(objtype)

    @staticmethod
    def __call__(getter_fn):
        return static_property(getter_fn)
    

class Token:
    tag = None
    def __init__(self, t):
        self.tag = t

    def to_string(self):
        return str(self.tag)
    def emit(self,*s):
        if len(s) == 1:
            op = s[0]
            Code.emit_code(op,None)
        elif len(s) == 2:
            op = s[0]
            value = s[1]
            Code.emit_code(op,value)
        # for i in s:
        #     if isinstance(i,str):
        #         i = repr(i)
        #     print(i,end = ' ')
        # print()
    def load(self):
        self.emit(self.tag)

class Num(Token):
    def __init__(self, v : int):
        super().__init__(Tag.INTEGER)
        self.value = v
        self.type = Tag.BASIC

    def to_string(self):
        return '<INTEGER, ' + str(self.value) + '>'
    def load(self):
        self.emit(f"load_constant",self.value)

class Real(Token):
    def __init__(self,value : float):
        self.value = value
        super().__init__(Tag.REAL)
    def to_string(self):
        return f"<REAL, {self.value}"
    def load(self):
        self.emit(f"load_constant",self.value)

class String(Token):
    def __init__(self, value : str):
        self.value = value
        super().__init__(Tag.STRING)
    def load(self):
        self.emit("load_constant",self.value)

class Char(Token):
    def __init__(self, value : str):
        self.value = value
        super().__init__(Tag.CHAR)
    def load(self):
        self.emit("load_constant",self.value)
class Word(Token):
    _AND = None
    _OR = None
    _EQ = None
    _NE = None
    _LE = None
    _GE = None
    _minus = None
    _TRUE = None
    _FALSE = None
    _TEMP = None
    _ARROW = None

    lexeme = None
    def __init__(self,lexeme,tag):
        super().__init__(tag)
        self.lexeme = lexeme
    def to_string(self):
        return f"<{self.lexeme},{self.tag}>"

    def load(self):
        self.emit(f"compare {self.tag}({self.lexeme})")
    
    @static_property
    def AND(cls):
        if cls._AND is None:
            cls._AND = Word('AND',Tag.AND)
        return cls._AND
    @static_property
    def OR(cls):
        if cls._OR is None:
            cls._OR = Word('OR',Tag.OR)
        return cls._OR
    @static_property
    def EQ(cls):
        if cls._EQ is None:
            cls._EQ = Word('=',Tag.EQ)
        return cls._EQ
    @static_property
    def NE(cls):
        if cls._NE is None:
            cls._NE = Word('!=',Tag.NE)
        return cls._NE
    @static_property
    def LE(cls):
        if cls._LE is None:
            cls._LE = Word('<=',Tag.LE)
        return cls._LE
    @static_property
    def GE(cls):
        if cls._GE is None:
            cls._GE = Word('>=',Tag.GE)
        return cls._GE
    @static_property
    def minus(cls):
        if cls._minus is None:
            cls._minus = Word('minus',Tag.minus)
        return cls._minus
    @static_property
    def TRUE(cls):
        if cls._TRUE is None:
            cls._TRUE = Word('TRUE',Tag.TRUE)
        return cls._TRUE
    @static_property
    def FALSE(cls):
        if cls._FALSE is None:
            cls._FALSE = Word('FALSE',Tag.FALSE)
        return cls._FALSE
    @static_property
    def TEMP(cls):
        if cls._TEMP is None:
            cls._TEMP = Word('t',Tag.TEMP)
        return cls._TEMP
    @static_property
    def ARROW(cls):
        if cls._ARROW is None:
            cls._ARROW = Word('<-',Tag.ARROW)
        return cls._ARROW

