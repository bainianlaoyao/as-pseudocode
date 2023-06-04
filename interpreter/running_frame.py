class rFrame:
    def __init__(self,code,names : list,globals : list) -> None:
        self.pc = 0
        self.stack = []
        self.code = code
        self.names = names.copy()
        self.globals = globals
        
        self.args_num = 0
        