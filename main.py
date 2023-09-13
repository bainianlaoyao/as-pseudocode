from lexer import *
from paraser.paraser import *
from interpreter import *
# if __name__ == '__main__':

from wrapt_timeout_decorator import *

import sys
if __name__ == "__main__": 
    Code.dir_path = os.path.dirname(os.path.abspath(__file__))
    
    origin_sys_stdiin = sys.stdin
    code_file = "testcase/pop_sort.psdc"
    input_mode = 'stdin'
    if len(sys.argv) > 1:
        input_mode = 'stdin'
        code_file = sys.argv[-1]
        i = 1
        while i < len(sys.argv): 
            if sys.argv[i] == "--input":
                if i < len(sys.argv) - 1:
                    try:
                        i += 1
                        input_mode = sys.argv[i]
                    except:
                        print("please select input mode")
                        sys.exit(0)
                    if input_mode not in ("file", "std"):
                        raise ValueError("Invalid input mode. Use 'file' or 'std' after --input.")
                    # The last argument is the file address
                    if input_mode == "file":
                        try:
                            i+= 1
                            input_file = sys.argv[i]
                        except:
                            print("please select input mode")
                            sys.exit(0)
            i += 1
    else:
        if not code_file:
            print("no file")
            sys.exit(0)
        
    sys.stdin = open(code_file)
    lex = Lexer()
    parse = Paraser(lex)
    parse.program()
    
    print(Code.dir_path)
    if input_mode == "stdin":
        sys.stdin = origin_sys_stdiin
    elif input_mode == "file":
        sys.stdin = open(input_file)
        
    Code.compile_code()
    vm = VirtualMachine()
    @timeout(20)
    def run_timer(vm : VirtualMachine):
        vm.run_code()
        
        
    try:
        run_timer(vm)
    except TimeoutError:
        vm.error("timeout! Program running longer than 5 seconds, check if there is infinite loop in your code.")

    sys.exit(0)