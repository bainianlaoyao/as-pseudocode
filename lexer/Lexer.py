import sys
from symbols.Symbols import *
class static_property:#用来在定义类属性为类的实例
    def __init__(self, getter):
        self.__getter = getter

    def __get__(self, obj, objtype):
        return self.__getter(objtype)

    @staticmethod
    def __call__(getter_fn):
        return static_property(getter_fn)
    
class Tag:
    # 终结符号词法单元对应常量(由128开始，避开ascii码范围)

    # 基本数据类型
    INTEGER = 128
    REAL = 129
    CHAR = 0
    BOOLEAN = 0
    STRING = 130
    ARRAY = 131

    OF = 132

    # 条件表达式
    TRUE = 133
    FALSE = 134
    AND = 135
    OR = 136
    NOT = 137
    EQ = 138  # equal
    GE = 139  # greater equal
    LE = 140  # less equal
    NE = 141  # not equal

    # 变量
    ID = 142

    # 关键字
    IF = 143
    THEN = 144
    ELSE = 145
    ENDIF = 146
    ARROW = 148

    FOR = 147
    TO = 149
    DO = 150
    WHILE = 151
    REPEAT = 152
    UNTIL = 153
    BREAK = 0

    MINUS = 155
    TEMP = 156

class Token:
    def __init__(self, t):
        self.tag = t

    def to_string(self):
        return str(self.tag)

class Num(Token):
    def __init__(self, v : int):
        super().__init__(Tag.INTEGER)
        self.value = v

    def to_string(self):
        return str(self.value)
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

    def __init__(self,lexeme,tag):
        super().__init__(tag)
        self.lexeme = lexeme

    def to_string(self):
        return self.lexeme
    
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

class Real(Token):
    def __init__(self,value : float):
        self.value = value
        super().__init__(Tag.REAL)

class Lexer:
    line = 1
    peek = ''
    words = {}
    def reserve(word):
        Lexer.words[word.lexeme] = word
    def __init__(self):
        #保存保留字
        Lexer.reserve(Word('IF', Tag.IF))
        Lexer.reserve(Word('THEN',Tag.THEN))
        Lexer.reserve(Word('ELSE', Tag.ELSE))

        Lexer.reserve(Word('WHILE',Tag.WHILE))
        Lexer.reserve(Word("REPEAT",Tag.REPEAT))
        Lexer.reserve(Word("UNTIL",Tag.UNTIL))
        Lexer.reserve(Word('BREAK', Tag.BREAK))
        Lexer.reserve(Word('FOR',Tag.FOR))
        Lexer.reserve(Word('TO',Tag.TO))
        Lexer.reserve(Word('DO',Tag.DO))

        Lexer.reserve(Word.TRUE)
        Lexer.reserve(Word.FALSE)

        #四个基本类型
        Lexer.reserve(Type.Int)
        Lexer.reserve(Type.Float)
        Lexer.reserve(Type.String)
        Lexer.reserve(Type.Bool)
    
    def readch(*char):
        if not char: # 没有传入参数
            Lexer.peek = sys.stdin.read(1)
        else: #传入参数，只能为单个字符
            Lexer.readch()
            c = char[0]
            if(Lexer.peek != c):
                return False
            
            #当peek与c匹配时才会读取下一个
            peek = ''
            return True
    def scan():

        #filter of space and \n\t char
        flag = True
        while(flag):
            if Lexer.peek == ' ' or Lexer.peek == '\t':
                continue
            elif Lexer.peek == '\n':
                Lexer.line += 1
            else:
                break
        
        #can't use switch to be simplify, so use if-elif
        if Lexer.peek == '<':       #<- or <= or <
            next = Lexer.readch()
            if next =='-':
                return Word.ARROW
            elif next == '=':
                return Word.LE
            else:
                return Token('<')
        
        elif Lexer.peek == '>':     # >= or >
            if Lexer.readch('='):
                return  Word.GE
            else:
                return Token('>')
        elif Lexer.peek == '!':
            if Lexer.readch('='):
                return Word.NE
            else:
                return Token('!')
            
        #digit
        if Lexer.peek.isdigit():
            value = 0
            while Lexer.peek.isdigit():
                value = 10 * value + int(Lexer.peek)
                Lexer.readch()
            #check if real
            if Lexer.peek != '.':
                return Num(value)
            divid = 10
            Lexer.readch() #set peek to char followed by .
            while Lexer.peek.isdigit():
                value += int(Lexer.peek) / divid
                divid *= 10
                Lexer.readch()
            return Real(value)

        #id name
        if Lexer.peek.isalpha():
            name = ''
            while Lexer.peek.isalpha():
                name.append(Lexer.peek)
                Lexer.readch()
            #check if the name is be reverse
            word = Lexer.words.get(name,None)

            if word != None:     # if in the reserved words
                return word
            word = Word(name,Tag.ID)
            return Word

        #return any character in the end
        token = Token(Lexer.peek)
        Lexer.peek = ' '
        return token
    
                

        

        



