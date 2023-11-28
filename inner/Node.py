
from lexer import *
import sys

from lexer import Token, Type, Word

class Node:
    lexline = -1
    name = None
    def __init__(self):
        self.lexline = Lexer.line
    def error(self,msg : str):
        print(f"neer the line {self.lexline}. Error message: {msg}")
        sys.exit(0)


    lable = 0
    def newLabel(self):
        Node.lable += 1
        return Node.lable
    def emitLabel(self,i : int):
        Code.emit_label(i)
        #print(f"L{i}:",end = ' ')
    def emit(self,*s):
        if len(s) == 1:
            op = s[0]
            Code.emit_code(op,None)
        elif len(s) == 2:
            op = s[0]
            value = s[1]
            Code.emit_code(op,value)
        #for i in s:
            #print(i,end = ' ')
        #print()
    
class Expr(Node):
    def __init__(self,op : Token, type :Type):
        super().__init__()
        self.op = op
        self.type = type
    def gen(self):
        return self
    def reduce(self):
        return self
    def load(self):
        self.op.load()
    def jumping(self,true_out,false_out):
        self.emitjumps('',true_out,false_out)
        pass
    def emitjumps(self,test : str, true_out : int,false_out : int):
        #if out == 0, mean through
        if true_out != 0 and false_out != 0:
            self.emit(f'if_true_goto', true_out)
            self.emit(f'goto',false_out)
        elif true_out != 0:
            self.emit(f'if_true_goto',true_out)
        elif false_out != 0:
            self.emit(f'if_false_goto',false_out)

    def to_string(self):
        return self.op.to_string()
    
class BuiltIn(Expr):
    def __init__(self,op : Token,type : Type,args):
        self.args = args
        super().__init__(op,type)
    def load(self):
        for i in self.args:
            i.load()
        self.emit(self.op.lexeme)

class call_function(Expr):
    def __init__(self,name : Word,type : Type,args : list[Expr]):
        super().__init__(name,type)
        self.args = args
        
        #check
        set_types = Code.frames[name.lexeme].args_type
        if len(self.args) == len(set_types):
            for i in range(len(self.args)):
                if isinstance(set_types[i],list):
                    if self.args[i].type not in set_types[i]:
                        self.error(F"args type error:arg {i + 1} type error")
                elif self.args[i].type != set_types[i]:
                    self.error(F"args type error:arg {i + 1} type error")
                if Type.is_pointer(set_types[i]):
                    if not isinstance(self.args[i],Id):
                        self.error("When you use BYREF, args need be a ID")
                    self.args[i].type = Type.to_pointer(self.args[i].type)
        else:
            self.error(f"args number error, need {len(set_types)}, but given {len(self.args)}")
    def load(self): #函数字节码的开头依次store参数
        for i in range(1,len(self.args)+1):
            if Type.is_pointer(self.args[-i].type):
                Constant(self.args[-i].offset).load()
            else:
                self.args[-i].load()
        self.emit("call_func",self.op.lexeme)
    def jumping(self,true_out,false_out):
        self.load()
        self.emitjumps('',true_out,false_out)


class Id(Expr):
    def __init__(self,id : Word,type : Type,offset : int,scope : int):
        super().__init__(id,type)
        self.offset = offset
        self.scope = scope
    def load(self):
        if self.scope == 1:#global
            op = 'load_id_global'
        else:
            op = 'load_id_local'
        self.emit(op,self.offset)
    def jumping(self, true_out, false_out):
        # if self.scope == 1:#global
        #     op = 'load_id_global'
        # else:
        #     op = 'load_id_local'
        # self.emit(op,self.offset)
        self.load()
        self.emitjumps('',true_out,false_out)
        

class Pointer(Id):
    def __init__(self, id: Word, type: Type, offset: int, scope: int):
        super().__init__(id, type, offset, scope)
    def load(self):
        super().load()
        op = 'load_ptr_global' if self.scope-1 == 1 else 'load_ptr_local'
        self.emit(op)
        # self.emit("load_ptr")
    def load_ptr_val(self):
        if self.scope == 1:#global
            op = 'load_id_global'
        else:
            op = 'load_id_local'
        self.emit(op,self.offset)

class Op(Expr):
    def __init__(self,tok : Token,type : Type):
        super().__init__(tok,type)
    
    def reduce(self):
        x : Expr= self.gen()
        t = Temp(self.type)
        x.load()
        return t

class Arith(Op): #双目运算符
    expr1 : Expr
    expr2 : Expr
    def __init__(self,tok : Token,expr1 : Expr,expr2 : Expr):
        super().__init__(tok,None) # type defined by two expr
       
        self.type = Type.max(tok,expr1.type,expr2.type)
        if self.type == None:
            self.error('type error')
        self.expr1 = expr1
        self.expr2 = expr2
    def gen(self):
        return Arith(self.op,self.expr1.reduce(),self.expr2.reduce())
    def to_string(self):
        return self.expr1.to_string() + self.op.to_string() + self.expr2.to_string()
    def load(self):

        self.expr1.load()
        self.expr2.load()
        self.emit('arith_op',self.op.tag)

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
        if len(args) == 2: #指定类型
            super().__init__(args[0],args[1])
        elif len(args) == 1:#num
            super().__init__(Num(args[0]), Type.Integer)
   
    _TRUE = None
    _FALSE = None
    @static_property
    def TRUE(cls):
        if cls._TRUE is None:
            cls._TRUE = Constant(Word.TRUE,Type.Boolean)
        return cls._TRUE
    @static_property
    def FALSE(cls):
        if cls._FALSE is None:
            cls._FALSE = Constant(Word.FALSE,Type.Boolean)
        return cls._FALSE
    def jumping(self, true_out, false_out):
        if self == Constant.TRUE and true_out != 0:
            self.emit(f"goto",true_out)
        elif self == Constant.FALSE and false_out != 0:
            self.emit(f"goto",false_out)
    # def load(self):
    #     if self.type != Type.Boolean:
    #         self.op.load()
    #         return
    #     if self.op == Word.TRUE:
    #         self.emit("load_constant",True)
    #     else:
    #         self.emit("load_constant",False)
class Logical(Expr):#AND OR NOT
    expr1 : Expr
    expr2 : Expr
    def __init__(self,tok : Token,e1 : Expr,e2 : Expr):
        super().__init__(tok,None)
        self.expr1 = e1
        self.expr2 = e2
        self.type = self.check(self.expr1.type,self.expr2.type)

        #type check
        if self.type == None:
            self.error("type error")


    def check(self,p1 : Type,p2 : Type):
        if p1 == p2 == Type.Boolean:
            return Type.Boolean
        else:
            return None
    def load(self):
        f : int = self.newLabel()
        a : int = self.newLabel()
        self.jumping(0,f)
        self.emit("load_constant",True)
        self.emit(f"goto",a)
        self.emitLabel(f)
        self.emit("load_constant",False)
        self.emitLabel(a)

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
        # self.expr1.load()
        self.expr1.jumping(label,true_out)
        
class Rel(Logical):
    def __init__(self,tok : Token,e1 : Expr,e2 : Expr):
        super().__init__(tok,e1,e2)
    
    def check(self,p1: Type, p2: Type):
        if isinstance(p1,Array) or isinstance(p2,Array):
            return None
        elif p1 == p2:
            return Type.Boolean
        elif Type.numeric(p1) and Type.numeric(p2):
            return Type.Boolean
        else:
            return None
    def jumping(self, true_out, false_out):
        # a = self.expr1.reduce()
        # b = self.expr2.reduce()

        self.expr1.load()
        self.expr2.load()
        self.emit("compare_op",self.op.tag)
        # self.op.load()
        # test = a.to_string() + self.op.to_string() + b.to_string()
        self.emitjumps('',true_out,false_out)
class For_rel(Rel):
    def __init__(self, e1: Expr, e2: Expr,step:Expr):
        super().__init__(Word.LE, e1, e2)
        self.step = step
    def jumping(self,true_out,false_out):
        self.expr1.load()
        self.expr2.load()
        self.step.load()
        self.emit("for_rel_change_sign")
        self.emit("compare_op",self.op.tag)
        self.emitjumps('',true_out,false_out)
        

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
    
    def load(self):
        op = "load_subscr"
        self.array.load()
        self.index.load()
        self.emit(op)

class Access_struct(Op):
    def __init__(self, id_f:Expr, id_s : Id):
        super().__init__(Word('.',Tag.ID),id_s.type)
        self.id_f = id_f
        self.index = id_s.offset
    def load(self):
        self.id_f.load()
        Num(self.index).load()
        self.emit('load_subscr')
        
class Access_string(Op):
    def __init__(self, str:Id, index : Expr):
        super().__init__(Word('[]',Tag.ID),Type.String)
        self.str = str
        self.index = index
    def load(self):
        self.str.load()
        self.index.load()
        self.emit('load_str')