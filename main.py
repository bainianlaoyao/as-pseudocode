from lexer import *
from paraser.paraser import *
from interpreter import *
# if __name__ == '__main__':
import signal

import sys
if __name__ == "__main__": 
    Code.dir_path = os.path.dirname(os.path.abspath(__file__))
    
    origin_sys_stdiin = sys.stdin
    code_file = Code.dir_path + "/testcase/OUTPUT.psdc"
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