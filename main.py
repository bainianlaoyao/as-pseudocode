from dis import COMPILER_FLAG_NAMES
import json
from lexer import *
from paraser.paraser import *
from interpreter import *
# if __name__ == '__main__':
import signal

import sys
if __name__ == "__main__": 
    Code.dir_path = os.path.dirname(os.path.abspath(__file__))
    #default
    origin_sys_stdiin = sys.stdin
    code_file = Code.dir_path + "/testcase/file_read.psdc"
    input_mode = 'stdin'
    input_file = ""
    
    if len(sys.argv) == 2:
        arg = sys.argv[-1]
        if arg == '--config':
            with open("config.json") as config_file:
                config = json.load(config_file)
            print(config)
            code_file = config["code_file"]
            input_mode = config["input_mode"]
            input_file = config["input_file"]
        else:
            code_file = Code.dir_path + arg
    else:
        if not code_file:
            print("no file")
            sys.exit(0)
        
    sys.stdin = open(code_file)
    lex = Lexer()
    parse = Paraser(lex)
    parse.program()
    vm = VirtualMachine()
    # print(Code.dir_path)
    if input_mode == "stdin":
        sys.stdin = origin_sys_stdiin
    elif input_mode == "file":
        sys.stdin = open(input_file)
        
    Code.compile_code()
    def signal_handler(signum, frame):
        raise Exception("Timed out!")

    signal.signal(signal.SIGALRM, signal_handler)
    signal.alarm(30)   # Ten seconds
    
    try:
        vm.run_code()
    except Exception:
        print()
        print("Program running longer than 30 seconds, check if there is infinite loop in your code.")
    
    sys.exit(0)