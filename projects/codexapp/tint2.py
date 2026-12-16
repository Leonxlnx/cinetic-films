from tintstudy import *
B=source('tint_b.test')
C=B.replace('float k=sat(act.x);','float k=sat(act.x)*.74;').replace('3.37','3.99').replace('-.166,.021,.207','-.103,.026,.153').replace('.354','.44').replace('.178,.26,.294','.255,.313,.37')
picture_study('tint-b',['',B,C],[45,87,1046,1257,2179],448)
save(SEE/'tint-b-version.json',{'b':B,'c':C})
