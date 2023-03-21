flag = True
l = []
while flag:
    a = input()
    if a:
        l.append(a)
    else:
        break
for i in range(len(l) // 2):
    print(l[i] , end = '    ')
    print(l[i + len(l) // 2])
