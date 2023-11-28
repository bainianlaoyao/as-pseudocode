from inner import *
from lexer.Type import *
from env.Env import *
import sys
from typing import Tuple

class Paraser:
    look:Token #向前看符号
    env : Env  #符号表
    used : int #用于变量声明的存储位置
    lex : Lexer ##词法分析器

    funcs : defaultdict #存储各个代码块
    name : str #存储当前block的name
    prev : str #存储调用者的name

    def __init__(self,lex : Lexer):
        self.lex = lex
        self.move()
        self.env = Env()
        self.used = 0
    def move(self):
        self.look = self.lex.scan()

    def error(self,msg : str):
        print(f"neer the line {self.lex.line}. Error message: {msg}")
        sys.exit(0)
    
    def match(self,tag : int):
        if self.look.tag == tag:
            
            self.move()
        else:
            self.error("syntax error")

    #大的要来力
    def program(self):
        if self.look.tag == Tag.BUILTEIN:
            self.env.builtin = True
            self.match(Tag.BUILTEIN)
        self.match(Tag.START) 
        # self.name = '__main__'  
        # self.funcs[self.name] = Code(self.name)     
        s : Stmt = self.stmts()
        begin = s.newLabel()
        after = s.newLabel()

        s.emitLabel(begin)
        s.gen(begin,after)
        s.emitLabel(after)
        self.match(Tag.END)
        if self.env.builtin:
            Code.save_builtin_func("builtin")
        #print(self.env.gen_names())
        # return Code.compile_code(),self.names #[None for i in range(self.used)]

    
    def stmts(self):
        if self.look.tag in [Tag.END,Tag.ELSE,Tag.ENDIF,Tag.ENDWHILE,Tag.UNTIL,Tag.ENDFUNCTION,Tag.ENDPROCEDURE,Tag.NEXT,Tag.ENDCASE,Tag.INTEGER,Tag.CHAR,Tag.STRING,Tag.OTHERWISE]:
            return Stmt.Null
        else:
            return Seq(self.stmt(),self.stmts())
    
    def stmt(self):
        x : Expr
        s : Stmt
        s1 : Stmt
        s2 : Stmt
        savedStmt : Stmt
        t = self.look.tag

        if t == Tag.IF:
            self.match(Tag.IF)
            x = self.bool()
            self.match(Tag.THEN)
            s1 : Stmt = self.stmts()
            if self.look.tag != Tag.ELSE:
                self.match(Tag.ENDIF)
                return If(x,s1)
            self.match(Tag.ELSE)
            s2 = self.stmts()
            self.match(Tag.ENDIF)
            return Else(x,s1,s2)
        elif t == Tag.WHILE:
            while_node = While()
            x = self.bool()
            savedStmt = Stmt.Enclosing
            Stmt.Enclosing = while_node
            self.match(Tag.WHILE)
            x = self.bool()
            # self.match(Tag.DO)
            s1 = self.stmts()
            self.match(Tag.ENDWHILE)
            while_node.init(x,s1)
            Stmt.Enclosing = savedStmt
            
            return while_node
        elif t == Tag.REPEAT:
            do_node = Do()
            savedStmt = Stmt.Enclosing
            Stmt.Enclosing = do_node
            self.match(Tag.REPEAT)
            s1 = self.stmts()
            self.match(Tag.UNTIL)
            x = self.bool()
            do_node.init(s1,x)
            Stmt.Enclosing = savedStmt
            return do_node

        elif t == Tag.BREAK:
            self.match(Tag.BREAK)
            return Break()
        elif t in [Tag.DECLARE, Tag.FUNCTION,Tag.PROCEDURE,Tag.TYPE]:
            self.decl()
        elif t == Tag.OUTPUT:
            self.match(Tag.OUTPUT)
            bools = []
            while True:
                bools.append(self.bool())
                if self.look.tag != ',':
                    break
                self.match(',')
            if not bools:
                self.error("no expression after OUTPUT statement")
            return Output(bools)
        elif t == Tag.INPUT:
            self.match(Tag.INPUT)
            # tok : Word  = self.look
            # self.match(Tag.ID)
            # id = self.env.get(tok)
            # if id == None:
            #     self.error(f"{tok.to_string()} Not declared before access")
            # last_acc = None
            # while self.look.tag in ['[','.']:
            #     if self.look.tag == '[':
            #         id = self.offset(id)
            #         last_acc = '['
            #     else:
            #         id = self.struct(id)
            #         last_acc = '.'
            id,last_acc = self.id_get()
            return INPUT(id,last_acc)
        elif t == Tag.RETURN:
            if self.env.frames_type[-1] != 1:
                self.error("RETURN can only exist in FUNCTION block")
            self.match(Tag.RETURN)
            x : Expr = self.bool()
            return Return(x)
        elif t == Tag.CALL:
            self.move()
            name = self.look
            self.match(Tag.ID)
            args = []
            if self.look.tag == '(':
                args = self.touple(self.bool)
                # self.error(f"syntax error: {self.look.lexeme} is a procedure")

            # args = self.touple(self.bool)
            return call_procedure(name,args)
        elif t == Tag.FOR:
            self.move()
            tok = self.look
            self.match(Tag.ID)
            id = self.env.get(tok)
            if id == None:
                id = Id(tok,Type.Integer,self.env.get_used(),self.env.get_scope())
                Code.add_names(Type.Integer)
                self.env.put(tok,id)
            self.match(Tag.ARROW)
            v : Expr= self.expr()
            self.match(Tag.TO)
            end_v : Expr = self.expr()
            step = Constant(1)
            if self.look.tag == Tag.STEP:
                self.move()
                step = self.expr()
            
            
            s = self.stmts()
            self.match(Tag.NEXT)
            tok = self.look
            self.match(Tag.ID)
            if self.env.get(tok) != id:
                self.error("must inc cloest index first")
            return For(id,v,end_v,s,step)
        elif t == Tag.CASE:
            self.match(Tag.CASE)
            self.match(Tag.OF)
            target = self.bool()
            cases = []
            stmts = []
            while self.look.tag not in [Tag.ENDCASE,Tag.OTHERWISE]:
                cases.append(self.bool())
                self.match(":")
                stmts.append(self.stmts())
            if self.look.tag == Tag.OTHERWISE:
                self.match(Tag.OTHERWISE)
                self.match(":")
                other = self.stmts()
            else:
                other = None
            self.match(Tag.ENDCASE)
            return Case(target,cases,stmts,other)
        elif t == Tag.OPENFILE:
            self.move()
            file_identifier = self.bool()
            self.match(Tag.FOR)
            tok : Token = self.look
            if tok.tag not in [Tag.READ,Tag.APPEND,Tag.WRITE]:
                self.error("only support read, write, append")
            self.move()
            return Open_file(file_identifier,tok)
        elif t == Tag.READFILE:
            self.move()
            file_identifier = self.bool()
            self.match(',')
            id, last_acc = self.id_get()
            
            if file_identifier == None:
                self.error("missing or incorrect argument")
            return Read_file(file_identifier,id,last_acc)
        elif t == Tag.WRITEFILE:
            self.move()
            file_identifier = self.bool()
            self.match(',')
            data = self.bool()
            if data == None:
                self.error("missing or incorrect argument")
            return Write_file(file_identifier,data)
        elif t == Tag.CLOSEFILE:
            self.move()
            file_identifier = self.bool()
            if file_identifier == None:
                self.error("missing or incorrect argument")
            return Close_file(file_identifier)
        elif t == '@':
            self.move()
            args = self.touple(self.bool)
            self.match('@')
            return ByteCode(args)
        else:
            return self.assigh()
        
    def decl(self):#写出分派, 对应三种情况, 在inner中新增function和procedure类型
        t = self.look.tag
        if t == Tag.DECLARE:
            self.match(Tag.DECLARE)#可以直接move提高效率, 但是为了稳定性暂时不改
            self.id_type()
        elif t == Tag.PROCEDURE:
            self.match(Tag.PROCEDURE)
            tok : Word = self.look
            self.env.push(tok.lexeme,2)
            self.match(Tag.ID)
            if self.look.tag == '(':
                self.touple(self.arg_id_type)
            # self.match('(')
            # self.arg()
            # while self.look.tag == ',':
            #     self.match(',')
            #     self.arg()
            # self.match(')')
            s : Stmt = self.stmts() 

            begin = s.newLabel()
            after = s.newLabel()

            s.emitLabel(begin)
            s.gen(begin,after)
            s.emitLabel(after)
            s.emit("load_constant",'None')
            s.emit("Return")
            self.match(Tag.ENDPROCEDURE)
            self.env.pop()
        elif t == Tag.FUNCTION:
            self.match(Tag.FUNCTION)
            tok : Word = self.look
            self.env.push(tok.lexeme,1)
            self.match(Tag.ID)
            if self.look.tag == '(':
                self.touple(self.arg_id_type)
            self.match(Tag.RETURNS)
            type = self.type()
            Code.set_func_type(type)
            s : Stmt = self.stmts() 

            begin = s.newLabel()
            after = s.newLabel()

            s.emitLabel(begin)
            s.gen(begin,after)
            s.emitLabel(after)
            s.emit ("load_constant",'None')
            s.emit("Return")
            self.match(Tag.ENDFUNCTION)
            self.env.pop()
        elif t == Tag.TYPE:
            self.match(Tag.TYPE)
            name : Word = self.look
            self.match(Tag.ID)
            self.env.push(name.lexeme,-1)
            while True:
                self.match(Tag.DECLARE)#
                tok = self.look
                self.match(Tag.ID)
                self.match(':')
                type = self.type()
                id = Id(tok,type,self.env.get_used(),self.env.get_scope())
                #Code.add_names(type)
                self.env.put(tok,id)
                if self.look.tag == Tag.ENDTYPE:
                    break
            self.match(Tag.ENDTYPE)
            Lexer.reserve(Struct(name,self.env.pop()))
            
    def id_type(self):
        id_list = []
        while self.look.tag != ':':
            tok = self.look
            self.match(Tag.ID)
            id_list.append(tok)
            if self.look.tag == ',':
                self.move()
        self.match(':')
        type = self.type()
        for i in id_list:
            id = Id(i,type,self.env.get_used(),self.env.get_scope())
            self.env.put(i,id)
            Code.add_names(type)
    
    def arg_id_type(self, is_pointer : bool = False):
        id_list = []
        while self.look.tag != ':':
            tok = self.look
            self.match(Tag.ID)
            id_list.append(tok)
            if self.look.tag == ',':
                self.move()
        self.match(':')
        if self.look.tag == "$":
            self.move()
            type = self.touple(self.type)
        else:
            type = self.type()
        # if is_pointer:
        #     type = Type.to_pointer(type)
        for i in id_list:
            if is_pointer:
                type = Type.to_pointer(type[0])
                id = Pointer(i,type,self.env.get_used(),self.env.get_scope())
            else:  
                id = Id(i,type,self.env.get_used(),self.env.get_scope())
            self.env.put(i,id)
            if isinstance(type,list):
                Code.add_names(type[0])
            else:
                Code.add_names(type)
            Code.add_func_arg_type(type)
            Code.emit_code('store_id_arg',id.offset)
    def touple(self,elem_method):
        elems = []
        self.match('(')
        if elem_method == self.arg_id_type:
            #对函数定义arg特判
            is_pointer = False
            if self.look.tag != ')':
                
                match(self.look.tag):
                    case Tag.BYREF:
                        is_pointer = True
                        self.move()
                    case Tag.BYVAL:
                        is_pointer = False
                        self.move()
                
                elems.append(elem_method(is_pointer))
            while self.look.tag != ')':
                self.match(',')
                
                match(self.look.tag):
                    case Tag.BYREF:
                        is_pointer = True
                        self.move()
                    case Tag.BYVAL:
                        is_pointer = False
                        self.move()
                
                        
                elems.append(elem_method(is_pointer))   
         
        else:
            if self.look.tag != ')':
                elems.append(elem_method())
            while self.look.tag != ')':
                self.match(',')
                elems.append(elem_method())
        self.match(')')
        return elems
        
    def type(self):
        p = self.look
        if p.tag == Tag.BASIC:
            self.match(Tag.BASIC)
            return p
        elif p.tag == Tag.ARRAY:
            self.match(Tag.ARRAY)
            self.match('[')
            lower = []
            dimss = []
            while True:
                lotok = self.look
                self.match(Tag.INTEGER)
                self.match(':')
                uptok = self.look
                self.match(Tag.INTEGER)
                lower.append(lotok.value)
                dimss.append(uptok.value - lotok.value+1)
                if self.look.tag == ',':
                    self.match(',')
                else:
                    self.match(']')
                    break
            self.match(Tag.OF)
            p = self.type()

            return self.dims(p,lower,dimss)
        elif p.tag == Tag.STRUCT:
            self.match(Tag.STRUCT)
            return p
        else:
            self.error('sytanx error')
    def dims(self,p : Type,lower : list,dimss:list):
        length = 1
        # shape = []
        for i in range(-1,-1-len(dimss),-1):
            length *= dimss[i]
            # shape.append(length)
        p = Array(length,lower,dimss,p)
        return p        
            

    def assigh(self):
        stmt : Stmt
        id, last_acc = self.id_get()
        self.match(Tag.ARROW)
        if last_acc == None:
            if Type.is_pointer(id.type):
                return SetPtr(id,self.bool())
            return Set(id,self.bool())
        elif last_acc == '[':
            return SetElem(id,self.bool())
        elif last_acc == '.':
            return SetStruct(id,self.bool())

    def id_get(self) -> Tuple[Id, str]:
        t : Token = self.look
        self.match(Tag.ID)
        id = self.env.get(t)
        if id == None:
            self.error(t.to_string() + " Not declared before access")
        last_acc = None
        while self.look.tag in ['[','.']:
            if self.look.tag == '[':
                id = self.offset(id)
                last_acc = '['
            else:
                id = self.struct(id)
                last_acc = '.'
        return id,last_acc


    def bool(self) -> Expr:
        x = self.join()
        while self.look.tag == Tag.OR:
            tok = self.look
            self.move()
            x = Or(tok,x,self.join())

        return x

    def join(self) -> Expr:
        x = self.equality()
        while self.look.tag == Tag.AND:
            tok = self.look
            self.move()
            x = And(tok,x,self.equality())
        return x
    
    def equality(self) -> Expr:
        x = self.rel()
        while self.look.tag == '=' or self.look.tag == Tag.NE:
            tok = self.look
            self.move()
            x = Rel(tok,x,self.rel())
        return x
    def rel(self) -> Expr:
        x = self.expr()
        if self.look.tag in ['<','>',Tag.GE,Tag.LE]:
            tok = self.look
            self.move()
            return Rel(tok,x,self.expr())
        else:
            return x
    
    def expr(self) -> Expr:
        x = self.term()
        while self.look.tag in ['+','-','&']:
            tok = self.look
            self.move()
            x = Arith(tok,x,self.term())
        return x
    
    def term(self) -> Expr:
        x = self.unary()
        while self.look.tag in ['*' , '/' , Tag.DIV,Tag.MOD]:
            tok = self.look
            self.move()
            x = Arith(tok,x,self.unary())
        return x
    def unary(self) -> Expr:
        if self.look.tag == Tag.NOT:
            tok = self.look
            self.move()
            return Not(tok,self.unary())
        elif self.look.tag == '-':
            self.move()
            return Arith(Token('*'),Constant(-1),self.factor())
        else:
            return self.factor()
    
    def factor(self) -> Expr:
        x : Expr = None
        if self.look.tag == '(':
            self.move()
            x = self.bool()
            self.match(')')
            return x
        elif self.look.tag == Tag.INTEGER:
            x = Constant(self.look,Type.Integer)
            self.move()
            return x
        elif self.look.tag == Tag.REAL:
            x = Constant(self.look,Type.Real)
            self.move()
            return x
        elif self.look.tag == Tag.STRING:
            x = Constant(self.look,Type.String)
            self.move()
            return x
        elif self.look.tag == Tag.CHAR:
            x = Constant(self.look,Type.Char)
            self.move()
            return x
        elif self.look.tag == Tag.TRUE:
            x = Constant.TRUE
            self.move()
            return x
        elif self.look.tag == Tag.FALSE:
            x= Constant.FALSE
            self.move()
            return x
        elif self.look.tag == Tag.ID:
            if self.look.lexeme in Code.frames:
                name  : Word= self.look
                self.match(Tag.ID)
                args = []
                if self.look.tag == '(':
                    args = self.touple(self.bool)
                    # self.error(f"syntax error: {name.lexeme} is a FUNCTION")
                # args = self.touple(self.bool)
                return call_function(name,Code.get_func_type(name.lexeme),args)
                
            id : Id = self.env.get(self.look)
            if id == None:
                self.error(self.look.to_string() + 'undeclared before access')
            self.move()
            while self.look.tag in ['[','.']:
                if self.look.tag == '[':
                    if id.type == Type.String:
                        id = self.str_offset(id)
                    else:
                        id = self.offset(id)
                elif self.look.tag == '.':
                    id =  self.struct(id)
            return id

        elif self.look.tag == Tag.MID:
            args = []
            op = self.look
            self.move()
            self.match('(')
            a1 = self.bool()
            if a1.type == Type.String:
                args.append(a1)
            else:
                self.error("type error")
            self.match(',')
            a2 = self.bool()
            self.match(',')
            a3 = self.bool()
            self.match(')')
            if a2.type == a3.type == Type.Integer:
                args.append(a2)
                args.append(a3)
            
            return BuiltIn(op,Type.String,args)
    def struct(self, a : Id) -> Access:
        while self.look.tag == '.':
            self.move()
            id = self.look
            a = Access_struct(a,a.type.get(id))
            self.match(Tag.ID)
        return a
    def str_offset(self, str : Id) -> Access_string:
        self.move()
        x = self.bool()
        self.match(']')
        return Access_string(str,x);
        
    def offset(self, a : Id) -> Access:
        i : Expr
        loc : Expr #继承id
        array : Array = a.type
        shape = array.shape
        size = array.size
        # self.match('[')
        # i = self.bool()
        # self.match(']')

        type = array.of 
        indices = []    
        self.match('[')
        while True:
            i = self.bool()
            indices.append(i)
            if self.look.tag == ']':
                self.match(']')
                break
            else:
                self.match(',')
            
        
        if len(indices) != len(shape):
            self.error("Number of indices does not match number of dimensions")
        index = Constant(0)
        for i in range(len(indices)):
            # if indices[i] >= shape[i]:
            #     raise IndexError("Index out of range")
            if i < len(indices)-1:
                t1 = Arith(Token('*') , Arith(Token('-'),indices[i],Constant(array.lower[i])) , Constant(size))
                t2 = Arith(Token(Tag.DIV),t1,Constant(shape[i+1]))
            else:
                t2 = Arith(Token('-'),indices[i],Constant(array.lower[i]))
            index = Arith(Token('+'), index , t2)
            # index += indices[i] * size // self.shape[i+1] if i < len(indices)-1 else indices[i]
        return Access(a,index,type)


