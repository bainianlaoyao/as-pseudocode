from lexer import *
from paraser.paraser import *

if __name__ == '__main__':
    import io
    import sys
    # inp = "START\n DECLARE a : INTEGER \n a <- (9 -5) / 5 * 5\n END\n"

    # sys.stdin = io.StringIO(inp)

    sys.stdin = open('testcase/pop_sort.psdc')
    lex = Lexer()
    parse = Paraser(lex)
    a,n = parse.program()
    for i in a:
        print(i)
    print(n)