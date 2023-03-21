from typing import List, DefaultDict
from collections import defaultdict


class Env:
    table : List[DefaultDict] = []
    
    def __init__(self):
        self.table = [defaultdict()]
    def put(self,w, i ):
        self.table[-1][w.lexeme] = i
    def get(self,w):
        for index in range(1,len(self.table) + 1):
            found = self.table[-index].get(w.lexeme,None)
            if found != None:
                return found
        else:
            return None
        
    def push(self,*env : defaultdict):
        if env:
            self.table.append(env[0])
        else:
            self.table.append(defaultdict())
    def pop(self):
        self.table.pop()

    def gen_names(self):
        n = []
        for v in self.table[-1].keys():
            n.append(v)
        return n


class Code:
    code = []
    labels = defaultdict(list)
    names = []
    def __init__(self,name):
        self.name = name
        self.code = []
        self.label = defaultdict(list)
    
    def emit_code(op:str,v):
        Code.code.append([op,v])
    def emit_label(i : int):
        index = len(Code.code)
        Code.labels[i]=index
    
    def compile_code():
        for i in range(len(Code.code)):
            if Code.code[i][0][-4:] == 'goto':
                Code.code[i][1] = Code.labels[Code.code[i][1]]

        return Code.code