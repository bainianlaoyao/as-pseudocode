from lexer import *
from paraser.paraser import *
from interpreter import *
# if __name__ == '__main__':

import sys

if len(sys.argv) == 2:
    if sys.argv[-1][-4:] == 'psdc':
        print(f"excuting {sys.argv[-1]}...")
        sys.stdin = open(sys.argv[-1])
else:
    sys.stdin = open('testcase/func_scope.psdc')
lex = Lexer()
parse = Paraser(lex)
parse.program()

vm = VirtualMachine(a,n)

vm.run_code()