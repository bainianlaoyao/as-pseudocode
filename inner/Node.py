from inner import *


class Node:
    lexline = 0
    def __init__(self):
        self.lexline = Lexer.line  
    def error(self,msg : str):
        print(f"neer the line {self.lexline}. Error message: {msg}")
        raise Exception()

    lable = 0
    def newLabel():
        Node.lable += 1
        return Node.lable
    def emitLabel(i : int):
        print(f"L{i}:")
    def emit(s):
        print(f"\n {s}")
    
class Expr(Node):
    def __init__(self,op : Token, type :Type):
        self.op = op
        self.type = type
    def gen(self):
        return self
    def reduce(self):
        return self
    def jumping(self,true_out,false_out):
        Node.emit(Expr.emitjumps(self.to_string(),true_out,false_out))
        pass
    def emitjumps(self,test : str, true_out : int,false_out : int):
        #if out == 0, mean through
        if true_out != 0 and false_out != 0:
            Node.emit(f'if {test} goto L{true_out}')
            Node.emit(f'goto L{false_out}')
        elif true_out != 0:
            Node.emit(f'if {test} goto L{true_out}')
        elif false_out != 0:
            Node.emit(f'iffalse {test} goto L{false_out}')

    def to_string(self):
        return self.op.to_string()
class Id(Expr):
    def __init__(self,id : Word,type : Type,offset : int):
        super().__init__(id,type)
        self.offset = offset


class Op(Expr):
    def __init__(self,tok : Token,type : Type):
        super().__init__(tok,type)
    
    def reduce(self):
        x : Expr= Op.gen()
        t = Temp(self.type)
        Node.emit(t.to_string() + '=' + x.to_string())
        return t

class Arith(Op): #双目运算符
    expr1 : Expr
    expr2 : Expr
    def __init__(self,tok : Token,expr1 : Expr,expr2 : Expr):
        super().__init__(tok,None) # type defined by two expr
        self.type = Type.max(expr1.type,expr2.type)
        if self.type == None:
            self.error('type error')
    def gen(self):
        return Arith(self.op,self.expr1.reduce(),self.expr2.reduce())
    def to_string(self):
        return self.expr1.to_string() + self.op.to_string() + self.expr2.to_string()
    
class Temp(Expr):
    count = 0
    number = 0
    def __init__(self,type: Type):
        super().__init__(Word.TEMP,type)
        Temp.count += 1
        self.number = Temp.count
    def to_string(self):
        return "t" + str(self.number)

class Constant(Expr):
    def __init__(self,*args):
        if len(args) == 2: #str
            super().__init__(self,args[0],args[1])
        elif len(args) == 1:#num
            super().__init__(Num(args[0]), Type.Integer)
        
    _TRUE = None
    _FALSE = None
    @static_property
    def TRUE(cls):
        if cls._TRUE is None:
            cls._TRUE = Constant(Word.TRUE,Tag.TRUE)
        return cls._TRUE
    @static_property
    def FALSE(cls):
        if cls._FALSE is None:
            cls._FALSE = Constant(Word.FALSE,Tag.FALSE)
        return cls._FALSE
    
    def jumping(self, true_out, false_out):
        if self == Constant.TRUE and true_out != 0:
            self.emit(f"goto L{true_out}")
        elif self == Constant.FALSE and false_out != 0:
            self.emit(f"goto L{false_out}")

class Logical(Expr):#AND OR NOT
    expr1 : Expr
    expr2 : Expr
    def __init__(self,tok : Token,e1 : Expr,e2 : Expr):
        super().__init__(tok,None)
        self.expr1 = e1
        self.expr2 = e2
        self.type = Logical.check(self.expr1.type,self.expr2.type)

        #type check
        if self.type == None:
            self.error("type error")


    def check(p1 : Type,p2 : Type):
        if p1 == p2 == Type.Boolean:
            return Type.Boolean
        else:
            return None

    def gen(self):
        f : int = self.newLabel()
        a : int = self.newLabel()
        temp : Temp = Temp(self.type)
        self.jumping(0,f)
        self.emit(temp.to_string() + " = TRUE")
        self.emit(f"goto L{a}")
        self.emitLabel(f)
        self.emit(temp.to_string() + " = False")
        self.emitLabel(a)
        return temp
    def to_string(self):
        return self.expr1.to_string()  + self.op.to_string() + self.expr2.to_string()
    
class Or(Logical):
    def __init__(self,tok : Token,e1 : Expr,e2 : Expr):
        super().__init__(tok,e1,e2)
    def jumping(self, true_out, false_out):
        label = true_out if true_out != 0 else self.newLabel()
        self.expr1.jumping(label,0)
        self.expr2.jumping(true_out,false_out)
        if true_out == 0:
            self.emitLabel(label)

class And(Logical):
    def __init__(self,tok : Token,e1 : Expr,e2 : Expr):
        super().__init__(tok,e1,e2)
    def jumping(self,true_out,false_out):
        label = false_out if false_out != 0 else self.newLabel()
        self.expr1.jumping(0,label)
        self.expr2.jumping(true_out,false_out)
        if false_out == 0:
            self.emitLabel(label)

class Not(Logical):
    def __init__(self,tok : Token,e1 : Expr):
        super().__init__(tok,e1,e1)
    def jumping(self, true_out, false_out):
        label = false_out if false_out != 0 else self.newLabel()
        self.expr1.jumping(false_out,true_out)

    def to_string(self):
        return self.op.to_string() + self.expr1.to_string()
    
class Rel(Logical):
    def __init__(self,tok : Token,e1 : Expr,e2 : Expr):
        super().__init__(tok,e1,e2)
    
    def check(p1: Type, p2: Type):
        if isinstance(p1,Array) or isinstance(p2,Array):
            return None
        elif p1 == p2:
            return Type.Boolean
        else:
            return None
    def jumping(self, true_out, false_out):
        a = self.expr1.reduce()
        b = self.expr2.reduce()

        test = a.to_string() + self.op.to_string() + b.to_string()
        self.emitjumps(test,true_out,false_out)


class Access(Op):
    array : Id
    index : Expr
    def __init__(self,a : Id,i : Expr,p :Type):
        super().__init__(Word('[]' , Tag.ARRAY) , p)
        self.array = a
        self.index = i

    def gen(self):
        return Access(self.array,self.index.reduce(),self.type)
    def jumping(self,t,f):
        self.emitjumps(self.reduce().to_string() , t,f)

    def to_string(self):
        return self.array.to_string() + f'[{self.index.to_string()}]'
    
class Stmt(Node):
    _Null = None
    @static_property
    def Null(cls):
        if cls._Null is None:
            cls._Null = Stmt()
        return cls._Null
    
    after = 0
    _Enclosing = None
    @static_property
    def Enclosing(cls):
        if cls._Enclosing is None:
            cls._Enclosing = Stmt.Null
        return cls._Enclosing
