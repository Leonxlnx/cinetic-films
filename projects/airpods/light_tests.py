from light import *
a=Lens(800)
p=Pods(a)
lines=Filaments(a)
for i in range(7):
    budget(HERE)
    a.begin(.93,.73)
    t=.5
    h=5.7;d=13
    view=T(0,0,-d)
    if i==3:view=lookat((.38,4.,12.45),(.0,.32,0.))
    if i==6:h=5.;d=9.;view=T(0,0,-d)
    if i!=6:
        p.draw({0:ear(0,-1.03,.22,-.1,14,146,-20.),1:ear(1,1.22,-.15,.42,-17.,32,38.)},h,d,view,key=1.32,cool=.91,contrast=1.8,rig=12.)
    pose=[R(17.,8.,12.)@S(1.27),R(3.,7.,-23.),R(6,-38,0),T(0,-1.23,.0),T(),T(),T()][i]
    power=[1.36,1.05,1.73,1.42,3.2,1.73,1.36][i]
    lines.draw(t,i,h,d,view,pose,power,pulse=.35,lines=136 if i!=4 else 42,focus=d,width=1.6,spread=2.1 if i==4 else 1.,hue=.3)
    a.save(f'sound{i}.png',bloom=.25)
