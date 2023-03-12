from typing import List, DefaultDict
from collections import defaultdict


class Env:
    table : List[DefaultDict] = []

    def put(w, i ):
        Env.table[-1][w] = i
    def get(w):
        for index in range(1,len(Env.table) + 1):
            found = Env.table[-index].get(w,None)
            if found != None:
                return found
        else:
            return None
        
    def push(self,*env : defaultdict):
        if env:
            self.table.append(env[0])
        else:
            self.table.append(defaultdict())
    def pop():
        Env.table.pop()