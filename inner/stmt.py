from inner.Node import *
from inner.Node import Expr, Id

class Stmt(Node):
    _Null = None
    _Enclosing = None 
    
    after = 0  
    def __init__(self):
        super().__init__()

    def gen(self,b,a):
        pass

    @static_property
    def Null(cls):
        if cls._Null is None:
            cls._Null = Stmt()
        return cls._Null
    
    @static_property
    def Enclosing(cls):
        if cls._Enclosing is None:
            cls._Enclosing = Stmt.Null
        return cls._Enclosing

class ByteCode(Stmt):
    def __init__(self,args):
        super().__init__()
        self.args = args[:-1]
        self.op = args[-1]
    def gen(self,b,a):
        for i in self.args:
            i.load()
        self.emit(self.op.op.value)

class Open_file(Stmt):
    def __init__(self, name : Expr, mode : Word):
        super().__init__()
        if name.type != Type.String:
            self.error("name should be STRING")
        self.file = name
        self.mode = mode
    def gen(self,a,b):
        self.file.load()
        self.emit("open_file",self.mode.lexeme)
class Read_file(Stmt):
    def __init__(self, name : Expr,id : Id, last_acc : str):
        super().__init__()
        if name.type != Type.String:
            self.error("name should be STRING")
        if id.type != Type.String:
            self.error("variable reveive file content should be type STRING")
        self.file = name
        self.id = id
        self.last_acc= last_acc
    def gen(self,a,b):
        self.file.load()
        self.emit("read_file")
        if self.last_acc == None:
            if self.id.scope == 1:
                op = "store_id_global"
            else:
                op = "store_id_local"
            self.emit(op, self.id.offset)
        elif self.last_acc == '[':
            op = 'store_subscr'
            self.id.array.load()
            self.id.index.load()
            self.emit(op)
        elif self.last_acc == '.':
            op = 'store_subscr'
            self.id.id_f.load()
            Num(self.id.index).load()
            self.emit(op)
        
class Write_file(Stmt):
    def __init__(self,name : Expr, data : Expr):
        super().__init__() 
        if data.type != Type.String:
            self.error("data should be STRING")
        self.file = name
        self.data = data
    def gen(self,a,b):
        self.file.load()
        self.data.load()
        self.emit("write_file")
class Close_file(Stmt):
    def __init__(self, name : Expr):
        super().__init__()
        if name.type != Type.String:
            self.error("name type should be STRING")
        self.file = name
    def gen(self,a,b):
        self.file.load()
        self.emit("close_file")
class Case(Stmt):
    def __init__(self,target:Expr,cases : list,stmts:list, other : Stmt):
        super().__init__()
        if len(cases) != len(stmts):
            self.error("cases mismatch stmts")
        self.target = target
        self.cases = cases
        self.stmts = stmts
        self.other = other
        for i in cases:
            if not Type.numeric(i.type):
                self.error("case value should be CHAR,INTEGER or REAL")
    def gen(self,b,a):
        label = [None,b]
        for i in range(len(self.cases)):
            self.emitLabel(label[(i+1)%2])
            label[i%2] = self.newLabel()
            Rel(Token(Tag.EQ),self.target,self.cases[i]).jumping(0,label[i%2])
            self.stmts[i].gen(label[(i+1)%2],label[i%2])
            self.emit("goto",a)
        if self.other:
            l = label[(len(self.cases)-1)%2]
            self.emitLabel(l)
            self.other.gen(l,a)

class call_procedure(Stmt):
    def __init__(self,name : Word,args : list[Expr]):
        super().__init__()
        self.args = args
        self.name = name.lexeme
        
        #check
        set_types = Code.frames[name.lexeme].args_type
        if len(self.args) == len(set_types):
            for i in range(len(self.args)):
                if self.args[i].type != set_types[i]:
                     self.error(f"args type error:arg {i} type error")
                if Type.is_pointer(set_types[i]):
                    if not isinstance(self.args[i],Id):
                        self.error("When you use BYREF, args need be a ID")
                    self.args[i].type = Type.to_pointer(self.args[i].type)
        else:
            self.error(f"args number error, need {len(set_types)}, but given {len(self.args)}")
    def gen(self,b,a): #函数字节码的开头依次store参数
        for i in range(1,len(self.args)+1):
            if Type.is_pointer(self.args[-i].type):
                Constant(self.args[-i].offset).load()
            else:
                self.args[-i].load()
        # for i in range(1,len(self.args)+1):
        #     self.args[-i].load()
        self.emit("call_func",self.name)
class Return(Stmt):
    def __init__(self, x: Expr):
        super().__init__()
        self.expr = x

    def gen(self, b, a):
        self.expr.load()
        self.emit('Return')
class INPUT(Stmt):
    def __init__(self,x : Op, last_acc : str):
        super().__init__()
        self.id = x
        self.last_acc = last_acc
    def gen(self, b, a):
        if self.last_acc == None:
            if self.id.scope == 1:
                op = "store_id_global"
            else:
                op = "store_id_local"
            self.emit('Input',self.id.type.lexeme)
            self.emit(op, self.id.offset)
        elif self.last_acc == '[':
            op = 'store_subscr'
            self.emit('Input',self.id.type.lexeme)
            self.id.array.load()
            self.id.index.load()
            self.emit(op)
        elif self.last_acc == '.':
            op = 'store_subscr'
            self.emit('Input',self.id.type.lexeme)
            self.id.id_f.load()
            Num(self.id.index).load()
            self.emit(op)
class Output(Stmt):
    def __init__(self, x: list[Expr]):
        super().__init__()
        self.exprs = x

    def gen(self, b, a):
        #输出项间空格
        # for i in self.exprs[:-1]:
        #     i.load()
        #     self.emit('output')
        #     self.emit("load_constant"," ")
        #     self.emit('output')
        # self.exprs[-1].load()
        # self.emit

        for i in self.exprs:
            i.load()
            self.emit('output')
        String("\n").load()
        self.emit('output')
        
class If(Stmt):
    def __init__(self, x: Expr, s: Stmt):
        super().__init__()
        self.expr = x
        self.stmt = s
        if self.expr.type != Type.Boolean:
            self.error("expr must be boolean")

    def gen(self, b, a):
        label = self.newLabel()
        self.expr.jumping(0, a)
        self.emitLabel(label)
        self.stmt.gen(label, a)

class Else(If):
    def __init__(self, x: Expr, s1: Stmt, s2: Stmt):
        super().__init__(x, s1)
        self.expr = x
        self.stmt1 = s1
        self.stmt2 = s2
        if self.expr.type != Type.Boolean:
            self.error("expr must be boolean")

    def gen(self, b, a):
        label1 = self.newLabel()
        label2 = self.newLabel()

        self.expr.jumping(0, label2)
        self.emitLabel(label1)
        self.stmt1.gen(label1, a)
        self.emit(f"goto", a)

        self.emitLabel(label2)
        self.stmt2.gen(label2, a)
class For(Stmt):
    def __init__(self,index : Id, start:Expr,end:Expr,s : Stmt,step : Expr):
        self.expr = For_rel(index,end,step)
        self.index = index
        self.start = start
        # self.rel = Rel(Word.LE)
        self.stmt = Seq(s,Set(self.index,Arith(Token('+'),self.index,step)))
    def gen(self, b: int, a: int):
        label1 = self.newLabel()
        Set(self.index,self.start).gen(b,label1)
        self.emitLabel(label1)
        self.expr.jumping(0, a)
        self.stmt.gen(label1, a)
        self.emit(f"goto", label1)        
    
class While(Stmt):
    def init(self, x: Expr, s: Stmt):
        super().__init__()
        self.expr = x
        self.stmt = s
        if self.expr.type != Type.Boolean:
            self.error("expr must be boolean")

    def gen(self, b: int, a: int):
        self.after = a
        self.expr.jumping(0, a)
        label = self.newLabel()
        self.emitLabel(label)
        self.stmt.gen(label, b)
        self.emit(f"goto", b)

class Do(Stmt):
    def init(self, s: Stmt, x: Expr):
        super().__init__()
        self.stmt = s
        self.expr = x
        if self.expr.type != Type.Boolean:
            self.error("expr must be boolean")

    def gen(self, b: int, a: int):
        self.after = a
        label = self.newLabel()
        self.stmt.gen(b, label)
        self.emitLabel(label)
        self.expr.jumping(b, 0)

class Set(Stmt):
    def __init__(self, i: Id, x: Expr):
        super().__init__()
        self.id = i
        self.expr = x 
        if Set.check(self.id.type, self.expr.type) == None:
            self.error("type error")

    def gen(self, b: int, a: int):
        self.expr.load()
        if self.id.scope == 1:
            op = "store_id_global"
        else:
            op = "store_id_local"
        self.emit(op, self.id.offset)

    @staticmethod
    def check(p1: Type, p2: Type):
        if Type.numeric(p1) and Type.numeric(p2):
            return p1
        elif p1 == p2 == Type.Boolean:
            return p1
        elif p1 == p2 == Type.String:
            return p1
        elif p1 == p2:
            return p1
        else:
            return None
    
class SetPtr(Stmt):
    def __init__(self, i: Pointer, x: Expr):
        super().__init__()
        self.id = i
        self.expr = x 
        if SetPtr.check(self.id.type, self.expr.type) == None:
            self.error("type error")
    def gen(self, b: int, a: int):
        self.expr.load()
        self.id.load_ptr_val()
        op = "store_ptr_global" if self.id.scope-1 == 1 else "store_ptr_local"
        self.emit(op)

    @staticmethod
    def check(p1: Type, p2: Type):
        if Type.numeric(p1) and Type.numeric(p2):
            return p1
        elif p1 == p2 == Type.Boolean:
            return p1
        elif p1 == p2 == Type.String:
            return p1
        elif p1 == p2:
            return p1
        else:
            return None
class Inc(Set):
    def __init__(self, i: Id,delta : int):
        super().__init__(i, Arith(Token('+'),i,Constant(delta)))
class SetElem(Stmt):
    def __init__(self, x: Access, y: Expr):
        super().__init__()
        self.array = x.array
        self.index = x.index
        self.expr = y
        if SetElem.check(x.type, y.type) == None:
            self.error("type error")

    def gen(self, b, a):
        # if self.array.scope == 1:
        #     op = 'store_subscr_global'
        # else:
        #     op = 'store_subscr_local'
        op = 'store_subscr'
        self.expr.load()
        self.array.load()
        self.index.load()
        self.emit(op)

    @staticmethod
    def check(p1: Type, p2: Type):
        if isinstance(p1, Array) or isinstance(p2, Array):
            return None
        elif p1 == p2:
            return p1
        elif Type.numeric(p1) and Type.numeric(p2):
            return p1
        else:
            return None
        
    def load(self, b, a):
        self.expr.load()
        self.array.load()
        self.index.load()
        self.emit('store_subscr')

class SetStruct(Stmt):
    def __init__(self, x: Access_struct, y: Expr):
        super().__init__()
        self.id_f = x.id_f
        self.index = x.index
        self.expr = y
        if SetElem.check(x.type, y.type) == None:
            self.error("type error")

    def gen(self, a, b):
        self.expr.load()
        self.id_f.load()
        Num(self.index).load()
        self.emit('store_subscr')
        
class Seq(Stmt):
    def __init__(self, s1: Stmt, s2: Stmt):
        super().__init__()
        self.stmt1 = s1
        self.stmt2 = s2
    
    def gen(self, b, a):
        if self.stmt1 == Stmt.Null or self.stmt1 == None:
            self.stmt2.gen(b, a)
        elif self.stmt2 == Stmt.Null or self.stmt2 == None:
            self.stmt1.gen(b, a)
        else:
            label = self.newLabel()
            self.stmt1.gen(b, label)
            self.emitLabel(label)
            self.stmt2.gen(label, a)

class Break(Stmt):
    stmt: Stmt
    def __init__(self):
        super().__init__()
        if self.stmt.Enclosing == Stmt.Null:
            self.error("unclosed break statement")
        self.stmt = Stmt.Enclosing

    def gen(self):
        self.emit(f"goto", self.stmt.after)

