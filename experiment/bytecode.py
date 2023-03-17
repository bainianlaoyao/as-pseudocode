import dis

def bb(a,b):
    a += 1
    b = aa(a)
    a += 2
    if a + 4< 5 - 3:
        print(a)
    else:
            return a+b
    

    


def aa ():
    a = 1
    a += 2
    bb(a,99)
    return a

dis.dis(bb)