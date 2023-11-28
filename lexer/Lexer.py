import sys

from lexer.Token import *
from lexer.Type import *



class Lexer:
    line = 1
    peek = ' '
    words = {}
    def reserve(word):
        Lexer.words[word.lexeme] = word
    def __init__(self):
        #保存保留字
        Lexer.reserve(Word("builtin",Tag.BUILTEIN))

        Lexer.reserve(Word('START',Tag.START))
        Lexer.reserve(Word('END',Tag.END))

        Lexer.reserve(Word('IF', Tag.IF))
        Lexer.reserve(Word('THEN',Tag.THEN))
        Lexer.reserve(Word('ELSE', Tag.ELSE))
        Lexer.reserve(Word('ENDIF', Tag.ENDIF))
        Lexer.reserve(Word("AND" , Tag.AND))
        Lexer.reserve(Word("OR" , Tag.OR))
        Lexer.reserve(Word("NOT", Tag.NOT))
        
        Lexer.reserve(Word("DIV",Tag.DIV))
        Lexer.reserve(Word("MOD",Tag.MOD))

        Lexer.reserve(Word('WHILE',Tag.WHILE))
        Lexer.reserve(Word('ENDWHILE',Tag.ENDWHILE))
        Lexer.reserve(Word("REPEAT",Tag.REPEAT))
        Lexer.reserve(Word("UNTIL",Tag.UNTIL))
        Lexer.reserve(Word('BREAK', Tag.BREAK))
        Lexer.reserve(Word('FOR',Tag.FOR))
        Lexer.reserve(Word('TO',Tag.TO))
        Lexer.reserve(Word('DO',Tag.DO))

        Lexer.reserve(Word.TRUE)
        Lexer.reserve(Word.FALSE)

        
        Lexer.reserve(Word('DECLARE',Tag.DECLARE))
        #5个基本类型
        Lexer.reserve(Type.Integer)
        Lexer.reserve(Type.Real)
        Lexer.reserve(Type.String)
        Lexer.reserve(Type.Boolean)
        Lexer.reserve(Type.Char)
    
        Lexer.reserve(Word("ARRAY" , Tag.ARRAY))
        Lexer.reserve(Word("OF",Tag.OF))
        Lexer.reserve(Word("MID" , Tag.MID))
        Lexer.reserve(Word('OUTPUT',Tag.OUTPUT))

        Lexer.reserve(Word("FUNCTION" , Tag.FUNCTION))
        Lexer.reserve(Word("ENDFUNCTION" , Tag.ENDFUNCTION))
        Lexer.reserve(Word("PROCEDURE", Tag.PROCEDURE))
        Lexer.reserve(Word("ENDPROCEDURE", Tag.ENDPROCEDURE))
        Lexer.reserve(Word("RETURNS", Tag.RETURNS))
        Lexer.reserve(Word("RETURN", Tag.RETURN))
        Lexer.reserve(Word("CALL", Tag.CALL))
        Lexer.reserve(Word("TYPE",Tag.TYPE))
        Lexer.reserve(Word("ENDTYPE",Tag.ENDTYPE))

        Lexer.reserve(Word("FOR",Tag.FOR))
        Lexer.reserve(Word("TO",Tag.TO))
        Lexer.reserve(Word("STEP",Tag.STEP))
        Lexer.reserve(Word("NEXT",Tag.NEXT))
        
        Lexer.reserve(Word("CASE",Tag.CASE))
        Lexer.reserve(Word("ENDCASE",Tag.ENDCASE))
        Lexer.reserve(Word("OTHERWISE",Tag.OTHERWISE))
        
        Lexer.reserve(Word("INPUT",Tag.INPUT))
        
        Lexer.reserve(Word("BYREF",Tag.BYREF))
        Lexer.reserve(Word("BYVAL",Tag.BYVAL))
        
        Lexer.reserve(Word("READ",Tag.READ))
        Lexer.reserve(Word("WRITE",Tag.WRITE))
        Lexer.reserve(Word("APPEND",Tag.APPEND))
        Lexer.reserve(Word("OPENFILE",Tag.OPENFILE))
        Lexer.reserve(Word("READFILE",Tag.READFILE))
        Lexer.reserve(Word("WRITEFILE",Tag.WRITEFILE))
        Lexer.reserve(Word("CLOSEFILE",Tag.CLOSEFILE))

        
    def readch(*char):
        if not char: # 没有传入参数
            Lexer.peek = sys.stdin.read(1)
        else: #传入参数，只能为单个字符
            Lexer.readch()
            c = char[0]
            if(Lexer.peek != c):
                return False
            
            #当peek与c匹配时才会读取下一个
            Lexer.peek = ' '
            return True
    def scan(self):
        #filter of space and \n\t char
        while(True):
            if Lexer.peek not in[' ','\t','\n']:
                break
            elif Lexer.peek == '\n':
                Lexer.line += 1
            Lexer.readch()
        if Lexer.peek == "/":
            if Lexer.readch('/'):
                while True:
                    if Lexer.readch('\n'):
                        Lexer.readch()
                        break
            else:
                return Token("/")
        
                    
                    
            
        if Lexer.peek == '<':       #<- or <= or <
            Lexer.readch()
            next = Lexer.peek
            if next =='-':
                Lexer.peek = ' '
                return Word.ARROW
            elif next == '=':
                Lexer.peek = ' '
                return Word.LE
            elif next == '>':
                Lexer.peek = ' '
                return Word.NE 
            else:
                Lexer.peek = ' '
                return Token('<')
        
        elif Lexer.peek == '>':     # >= or >
            if Lexer.readch('='):
                return  Word.GE
            else:
                return Token('>')
        
            
        #string 
        if Lexer.peek == '\"':
            value = ''
            # Lexer.readch()
            # value = value + Lexer.peek
            while not Lexer.readch('\"'):
                if Lexer.peek == '\\':
                    Lexer.readch()
                    if Lexer.peek == 'n':
                        Lexer.peek = '\n'
                value = value + Lexer.peek
            return String(value)
        #char
        if Lexer.peek == '\'':
            Lexer.readch()
            value = Lexer.peek
            while not Lexer.readch('\''):
                if Lexer.peek == '\\':
                    Lexer.readch()
                    if Lexer.peek == 'n':
                        Lexer.peek = '\n'
                value = value + Lexer.peek
            if len(value) > 1:
                return String(value)
            return Char(value)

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
            while Lexer.peek.isalpha() or Lexer.peek == "_" or Lexer.peek.isdigit():
                name = name + Lexer.peek
                Lexer.readch()
            #check if the name is be reverse
            word = Lexer.words.get(name,None)

            if word != None:     # if in the reserved words
                return word
            word = Word(name,Tag.ID)
            return word

        #return any character in the end
        token = Token(Lexer.peek)
        Lexer.peek = ' '
        return token
    
if __name__ == '__main__':
    import io
    inp = "IF a = 5 THEN\n     a <- a + 1\n     OUTPUT a\nENDIF\n"
    sys.stdin = io.StringIO(inp)

    print('code : \n' + inp)
    for i in range(100):
        a = Lexer().scan()
        print(a.to_string(),end=' ')
        

        



