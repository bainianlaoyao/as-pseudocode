import sys

b = ''
sys.stdin = open("experiment\print_test.txt")
while True:
    i = sys.stdin.read(1) 
    if i == '':
        break
    if i == '\\':
        if sys.stdin.read(1) == 'n':
            i = '\n'
    print(i)
    b = b + i
    
print(b)