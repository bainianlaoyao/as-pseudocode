from typing import List, DefaultDict
from collections import defaultdict
from lexer.Token import *
class Frame:
    def __init__(self):
        self.code = []
        self.names = []
        self.used = 0
        self.labels = defaultdict(int)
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
    names = ['main']
    
    def emit_code(op:str,v):
        Code.frames[Code.names[-1]].emit_code(op,v)
    def emit_label(i : int):
        Code.frames[Code.names[-1]].emit_label(i)

    def compile_code():
        for i in Code.frames.values():
            i.compile_code()
Code.emit_code('1',1)
Code.emit_label(2)
Code.emit_code('2',2)
Code.emit_code('goto',2)
Code.compile_code()
x = Code.frames
pass