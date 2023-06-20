from lexer import *
from paraser.paraser import *
from interpreter import *
# if __name__ == '__main__':


import sys

origin_sys_stdiin = sys.stdin
if len(sys.argv) == 2:
    if sys.argv[-1][-4:] == 'psdc':
        print(f"excuting {sys.argv[-1]}...")
        sys.stdin = open(sys.argv[-1])
else:
    sys.stdin = open('testcase/input.psdc')
lex = Lexer()
parse = Paraser(lex)
parse.program()
sys.stdin = origin_sys_stdiin
Code.compile_code()
vm = VirtualMachine()

vm.run_code()

sys.exit(0)