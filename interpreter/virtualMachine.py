import operator
from lexer.Tag import *
from env import *
from interpreter.running_frame import *
import sys
import random
import math
from typing import Dict, TextIO

class VirtualMachine:
    def __init__(self):
        self.open_files : Dict[str, TextIO] = {}
        main_f = Code.frames["main"]
        
        self.frames = [rFrame(main_f.code,main_f.names,main_f.names)]
        self.return_value = None
        self.frame : rFrame = self.frames[-1]

    def error(self,msg : str):
        print(f"Error message: {msg}")
        sys.exit(0)

    def run_code(self):
        #print("actual print during code run:")
        
        while self.frame.pc < len(self.frame.code):
            op,v = self.frame.code[self.frame.pc]
            code_fn = getattr(self, op, None)
            self.frame.pc +=1
            if not code_fn:            # pragma: no cover
                raise Exception()
            if v is None:
                code_fn()
            else:
                code_fn(v)
        if len(self.open_files) > 0:
            for name in self.open_files.keys():
                print(name)
            self.error("file(s) above not be closed when program end")
    def make_frame(self,name):
        f = Code.frames[name]
        return rFrame(f.code,f.names,self.frame.globals)
        
    def push_frame(self,name):
        self.frames.append(self.make_frame(name))
        self.frame = self.frames[-1]
    
    def pop_frame(self):
        self.frames.pop()
        self.frame = self.frames[-1]
            
    def top(self):
        return self.frame.stack[-1]

    def pop(self, i=0):
       
        return self.frame.stack.pop(-1-i)

    def pop_frame_v(self,i = -1):
        return self.frames[i].stack.pop()

    def push(self, *vals):
        
        self.frame.stack.extend(vals)

    def popn(self, n):
        
        if n:
            ret = self.frame.stack[-n:]
            self.frame.stack[-n:] = []
            return ret
        else:
            return []

    def peek(self, n):
        
        return self.frame.stack[-n]

    def jump(self, jump):
       
        self.frame.pc = jump

    def load_constant(self,v):
        self.push(v)
    

    #load id        
    def load_id_local(self,v):
        self.push(self.frame.names[v])
        
    def load_id_global(self,v):
        self.push(self.frame.globals[v])
    
    def load_ptr_local(self):
        addr = self.pop()
        self.push(self.frames[-2].names[addr])
        
    def load_ptr_global(self):
        addr = self.pop()
        self.push(self.frames[-2].globals[addr])        
    #store id
    def store_id_local(self,v):
        x = self.pop()
        self.frame.names[v] = x

    def store_id_global(self,v):
        x = self.pop()
        self.frame.globals[v] = x
    
    def store_id_arg(self,v):
        x = self.pop_frame_v(-2)
        self.frame.names[v] = x
    
    def store_ptr_local(self):
        v,addr = self.popn(2)
        self.frames[-2].names[addr] = v
    def store_ptr_global(self):
        v,addr = self.popn(2)
        self.frames[-2].globals[addr] = v
    compare_operators = {
        '<' : operator.lt,
        Tag.LE :  operator.le,
        Tag.EQ : operator.eq,
        '=' : operator.eq,
        Tag.NE : operator.ne,
        '>' : operator.gt,
        Tag.GE :  operator.ge,
    }
    def compare_op(self,op):
        a,b = self.popn(2)
        self.push(self.compare_operators[op](a,b))

    arith_operators = {
        '&' : operator.add,
        '*': operator.mul,
        'DIVIDE':   getattr(operator, 'div', lambda x, y: None),
        '/': operator.truediv,
        Tag.DIV:  operator.floordiv,
        Tag.MOD:   operator.mod,
        '+':      operator.add,
        '-': operator.sub,
        'SUBSCR':   operator.getitem,
        'LSHIFT':   operator.lshift,
        'RSHIFT':   operator.rshift,
    }

    def arith_op(self,op):
        a,b, = self.popn(2)
        self.push(self.arith_operators[op](a,b))


    def if_false_goto(self,jump):
        val = self.pop()
        if not val:
            self.jump(jump)
    def if_true_goto(self,jump):
        val = self.pop()
        if val:
            self.jump(jump)
    def goto(self,jump):
        self.jump(jump)
    
    def load_str(self):
        name,index = self.popn(2)
        self.push(name[int(index - 1)])
        
    def load_subscr(self):
        name,index = self.popn(2)
        self.push(name[int(index)])
        pass
    # def load_subscr_local(self):
    #     name,index = self.popn(2)
    #     self.push(name[int(index)])

    # def load_subscr_global(self):
    #     name,index = self.popn(2)
    #     self.push(name[int(index)])
    
    def store_subscr(self):
        val,name,index = self.popn(3)
        if isinstance(val,list):
            val = val.copy()
        name[int(index)] = val
        pass
    # def store_subscr_local(self):
    #     val,name,index = self.popn(3)
        
    #     name[int(index)] = val
    
    # def store_subscr_global(self):
    #     val,name,index = self.popn(3)
        
    #     name[int(index)] = val

    def output(self):
        v = self.pop()
        if v == True and is_decimal_or_integer(v) != 0:
            print("TRUE",end='')
        elif v == False and is_decimal_or_integer(v) != 0:
            print("FALSE",end='')
        else:
            print(v,end = '')

    def MID(self):
        s,i,l = self.popn(3)
        self.push(s[i-1:i-1+l])
        
    def Return(self): #key Word冲突 故大写R
        self.return_value = self.pop()
        self.pop_frame()
        self.push(self.return_value)

    def call_func(self,name):
        self.push_frame(name)
        
    def Input(self,type):
        v = input()
        if type == "INTEGER":
            if is_decimal_or_integer(v) != 0:
                self.error("input value is not a INTEGER")
            v = int(v)
        elif type == "REAL":
            if is_decimal_or_integer(v) != 1:
                self.error("input value is not a REAL")
            v = float(v)
        elif type == "CHAR":
            if len(v) != 1:
                self.error("input value not accept by type CHAR")
        self.push(v)
        
    def open_file(self,mode):
        file_name = self.pop()
        match mode:
            case "READ":
                mode = "r"
            case "WRITE":
                mode = "w+"
            case "APPEND":
                mode = "a"
        try :
            file = open("user_files/" + file_name,mode)
            self.open_files[file_name] = file
            if len(self.open_files) >= 10:
                self.error("you are open too many files(exceed to 10)")
        except FileNotFoundError:
            self.error(f"file <{file_name}> not be founded, please check")
    def read_file(self):
        file_name = self.pop()
        try:
            file = self.open_files.get(file_name,None)
            if file == None:
                self.error(f"file <{file_name}> not be opened, please check")
            line = file.readline()
            if line == '':
                self.error(f"file <{file_name}> is be read when already reach EOF")
            self.push(line.replace("\r",'').replace("\n",''))
        except FileNotFoundError:
            self.error(f"file <{file_name}> not be opened, please check")
    def write_file(self):
        file_name, data = self.popn(2)

        file = self.open_files.get(file_name,None)
        if file == None:
            self.error(f"file <{file_name}> not be opened, please check")
        if not file.writable():
            self.error(f"file <{file_name}> is not writable") 
        file.write(data + '\n')
        
    def close_file(self):
        file_name = self.pop()
    
        file = self.open_files.get(file_name,None)
        if file == None:
            self.error(f"file <{file_name}> not be opened, please check")
        file.close()
        del self.open_files[file_name]
    
    def eof(self):
        file_name = self.pop()
        file = self.open_files.get(file_name,None)
        if file == None:
            self.error(f"file <{file_name}> not be opened, please check")
        current_pos = file.tell()
        file.seek(0, 2)  # 将文件指针移动到文件末尾
        end_pos = file.tell()
        file.seek(current_pos)  # 将文件指针恢复到原来的位置
        self.push(current_pos == end_pos)
    
    def Len(self):
        v = self.pop()
        self.push(len(v))
    
    def lcase(self):
        v = self.pop()
        self.push(v.lower())
    
    def ucase(self):
        v = self.pop()
        self.push(v.upper())
    def Ord(self):
        v = self.pop()
        self.push(ord(v))
    def Chr(self):
        v = self.pop()
        self.push(chr(v))
    def Int(self):
        v = self.pop()
        self.push(int(v))
    def Rand(self):
        v = self.pop()
        self.push(random.random()*v)
    def Str(self):
        v = self.pop()
        self.push(str(v))
    def Float(self):
        v= self.pop()
        self.push(float(v))
    def for_rel_change_sign(self):
        step = self.pop()
        e2 = self.pop()
        e1 = self.pop()
        self.push(math.copysign(e1,step))
        self.push(math.copysign(e2,step))
        
def is_decimal_or_integer(string):
    try:
        int_value = int(string)
        return 0
    except ValueError:
        try:
            float_value = float(string)
            return 1
        except ValueError:
            return -1


