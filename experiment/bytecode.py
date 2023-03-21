import dis

def bb(a,b):
    a =a + 1
    b = aa(a)
    a += 2
    if a + 4< 5 - 3:
        print(a)
    else:
            return a+b
    

    


def aa ():
    a = [ 0,1]
    a[0] = 5
    b = a[0] * 5
    b = a[0]
    a = []


dis.dis(bb)