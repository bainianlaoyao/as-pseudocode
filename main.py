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
    sys.stdin = open('testcase/string_test.psdc')
lex = Lexer()
print("dev message:")
parse = Paraser(lex)
a,n = parse.program()

vm = VirtualMachine(a,n)

# for i in a:
#     print(i)
# print(n)
vm.run_code()