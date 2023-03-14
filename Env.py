from typing import List, DefaultDict
from collections import defaultdict


class Env:
    table : List[DefaultDict] = []

    def __init__(self):
        self.table = []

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