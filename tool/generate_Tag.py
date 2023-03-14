flag = True
cnt = 128
r = []
while flag:
    
    s = input()
    if s == 'end':
        break
    if not s:
        continue
    s.replace(' ','')
    while s[0] == ' ':
        s = s[1:]

    if s[0] =='#':
        r.append(s)
        continue
    while s[-1].isdigit():
        s = s[:-1]
    if s[-1] == '-':
        s = s[:-1]
    r.append(f'{s} {cnt}')
    cnt +=1
    

for i in r:
    print(i)