import operator
from lexer.Tag import *

class VirtualMachine:
    def __init__(self,code,names):
        self.code = code
        self.names = names
        self.pc = 0 #program counter
        self.stack = []

    def run_code(self):
        #print("actual print during code run:")
        while self.pc < len(self.code):
            op,v = self.code[self.pc]
            code_fn = getattr(self, op, None)
            self.pc +=1
            if not code_fn:            # pragma: no cover
                raise Exception()
            if v is None:
                code_fn()
            else:
                code_fn(v)
            
        
            
            
    def top(self):
        return self.stack[-1]

    def pop(self, i=0):
       
        return self.stack.pop(-1-i)

    def push(self, *vals):
        
        self.stack.extend(vals)

    def popn(self, n):
        
        if n:
            ret = self.stack[-n:]
            self.stack[-n:] = []
            return ret
        else:
            return []

    def peek(self, n):
        
        return self.stack[-n]

    def jump(self, jump):
       
        self.pc = jump

    def load_constant(self,v):
        self.push(v)
    
    def load_id(self,v):
        self.push(self.names[v])

    def store_id(self,v):
        x = self.pop()
        self.names[v] = x


    compare_operators = {
        '<' : operator.lt,
        Tag.LE :  operator.le,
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
        '/': operator.floordiv,
        Tag.DIV:  operator.truediv,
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
    
    def load_subscr(self):
        name,index = self.popn(2)
        self.push(name[int(index)])

    def store_subscr(self):
        val,name,index = self.popn(3)
        
        name[int(index)] = val

    def output(self):
        v = self.pop()
        print(v,end = '')

    def MID(self):
        s,i,l = self.popn(3)
        self.push(s[i-1:i-1+l])