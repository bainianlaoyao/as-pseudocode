import dis
out = 0
def aa():
    global out
    out = 1
    

dis.dis(aa)