import dis

def bb(a,b):
    a += 1
    aa(a)
    a += 2
    if a< 5:
        return a
    else:
            return a+b


def aa ():
    a = 1
    a += 2
    bb(a,99)
    return a


dis.dis(aa)
dis.dis(bb)