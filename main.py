from lexer import *
from paraser.paraser import *
from interpreter import *
if __name__ == '__main__':
    import io
    import sys
    # inp = "START\n DECLARE a : INTEGER \n a <- (9 -5) / 5 * 5\n END\n"

    # sys.stdin = io.StringIO(inp)
    if len(sys.argv) == 2:
        print(sys.argv)
        if sys.argv[-1][-4:] == 'psdc':
            sys.stdin = open(sys.argv[0])
    else:
        sys.stdin = open('testcase/2darray_test.psdc')
    lex = Lexer()
    parse = Paraser(lex)
    a,n = parse.program()

    vm = VirtualMachine(a,n)

    # for i in a:
    #     print(i)
    # print(n)
    vm.run_code()