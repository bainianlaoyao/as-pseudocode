from typing import List, DefaultDict
from collections import defaultdict
import pickle
import os


def is_picklable(obj):
    try:
        pickle.dumps(obj)
        return True
    except pickle.PicklingError:
        return False

# from lexer.Type import *

class Env:
    builtin : bool = False
    table : List[DefaultDict] = []
    names : List[str] = []
    frames_type : List[int] = [] #0 mian; 1 function; 2 procedure
    def __init__(self):
        try:
            builtins = Code.load_builtin_func("builtin")
            for name,obj in builtins:
                Code.frames[name] = obj
        except FileNotFoundError:
            pass
        
        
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
        self.is_builtin = False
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
    dir_path : str
    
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
            if not i.is_builtin:
                i.compile_code()
    def save_builtin_func(folder):
        
        for name in Code.frames.keys():
            if name != "main":
                print(name,is_picklable([name,Code.frames[name]]))
                with open(f"{Code.dir_path}/{folder}/{name}.pkl", "wb") as file:
                    pickle.dump([name,Code.frames[name]], file)
    def load_builtin_func(folder_path):
        loaded_objects = []  # 存储加载的对象
        folder_path = f"{Code.dir_path}/{folder_path}"
        # 获取文件夹中的所有文件
        file_names = os.listdir(folder_path)

        # 遍历文件夹中的所有文件
        for file_name in file_names:
            file_path = os.path.join(folder_path, file_name)

            # 检查文件是否为.pkl文件
            if file_name.endswith(".pkl"):
                try:
                    # 加载.pkl文件
                    with open(file_path, "rb") as file:
                        data = pickle.load(file)
                        # 将加载的对象添加到数组中
                        loaded_objects.append(data)
                except (pickle.PickleError, IOError) as e:
                    print(f"Error loading {file_name}: {str(e)}")
            else:
                print(f"Skipping non-PKL file: {file_name}")

        return loaded_objects