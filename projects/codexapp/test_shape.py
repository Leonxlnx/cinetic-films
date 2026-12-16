from desktop import *
from gap import Study,rows
s=TestApp(720,1.42)
pack=views()
for i in range(3):sheet(s,[(str(k),pack[k])for k in range(i*3,i*3+3)],'app'+str(i),cols=1)
s.stage=Study.stage.__get__(s)
for k in (0,1):
    s.gap=k
    sheet(s,rows(k,[8]),'ice'+str(k),cols=1)
