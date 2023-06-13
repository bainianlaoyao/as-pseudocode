from typing import List, DefaultDict
from collections import defaultdict
# from lexer.Type import *

class Env:
    table : List[DefaultDict] = []
    names : List[str] = []
    frames_type : List[int] = [] #0 mian; 1 function; 2 procedure
    def __init__(self):
        self.push('main',0)
    def put(self,w, i ):
        self.table[-1][w.lexeme] = i
    def get(self,w):
        for index in range(1,len(self.table) + 1):
            found = self.table[-index].get(w.lexeme,None)
            if found != None:
                return found
        else:
            return None
    def get_scope(self):
        return len(self.table)
    def get_used(self):
        v=Code.frames[Code.names[-1]].used 
        Code.frames[Code.names[-1]].used += 1
        return v
    def push(self,name : str,frame_type : int,*env : defaultdict):
        self.names.append(name)
        self.frames_type.append(frame_type)
        if env:
            self.table.append(env[0])
        else:
            self.table.append(defaultdict())
    def pop(self):
        self.names.pop()
        self.frames_type.pop()
        return self.table.pop()

    def gen_names(self):
        n = []
        for v in self.table[-1].keys():
            n.append(v)
        return n

class Frame:
    def __init__(self):
        self.code = []
        self.names = []
        self.used = 0
        self.labels = defaultdict(int)
        self.args_type = []
        self.type = None
        
    def emit_code(self,op,v):
        self.code.append([op,v])
    def emit_label(self,i):
        self.labels[i] = len(self.code)
    def compile_code(self):           
        for i in range(len(self.code)):
            if self.code[i][0][-4:] == 'goto': # test if op is goto
                self.code[i][1] = self.labels[self.code[i][1]] #replace label to real line

        
        
class Code:
    frames = defaultdict(Frame)
    names = Env.names
    
    def emit_code(op:str,v):
        Code.frames[Code.names[-1]].emit_code(op,v)
    def emit_label(i : int):
        Code.frames[Code.names[-1]].emit_label(i)
    def add_names(type):
        Code.frames[Code.names[-1]].names.append(type.assigh()) 
        # if type.tag == Tag.BASIC:
        #     Code.frames[Code.names[-1]].names.append(0)   
        # elif type.tag == Tag.ARRAY:
        #     Code.frames[Code.names[-1]].names.append([0 for i in range(type.size + 1)])
        # elif type.tag == Tag.STRUCT:
        #     Code
    def add_func_arg_type(type):
        Code.frames[Code.names[-1]].args_type.append(type)
    def set_func_type(type):
        Code.frames[Code.names[-1]].type = type
    def get_func_type(name):
        return Code.frames[name].type
    def compile_code():
        for i in Code.frames.values():
            i.compile_code()