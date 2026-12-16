from light import *
from city import City
a=Lens(960)
p=Pods(a)
lines=Filaments(a)
city=City(a)
for i,(l,r) in enumerate([
    ((-1.08,-.09,.4,14,146,-28.),(1.33,.16,-.51,-16.,32,28.)),
    ((-1.21,.26,0.,26,-48,-22.),(1.32,-.21,0.,-23.,-131,37.)),
    ((-1.3,-.08,-.1,-7,-82,-23.),(1.28,.2,.26,12.,-143,24.)),
    ((-1.33,.26,-.33,26,26,-32.),(1.26,-.22,.31,-8.,-155,27.)),
    ((-1.36,-.05,-.2,9,147,-21.),(1.29,.3,.22,-10.,45,32.)),
    ((-1.12,-.2,.3,14,145,-31.),(1.27,.39,-.56,-8.,-134,32.))
]):
    budget(HERE)
    a.begin(.98,.68)
    d=16;h=4.82
    if i>=4:
        city.draw(.68,lookat((.0,2.4,14),(0,1.9,0.)),5.,14,power=.74)
        a.rack(radius=23.,distance=12.,boost=1.28)
    p.draw({0:ear(0,*l),1:ear(1,*r)},h,d,key=1.36 if i<4 else 1.08,warm=1.22 if i>=4 else 0.,cool=.67 if i<4 else 0.,contrast=1.53,rig=-14.)
    if i in (0,1):lines.draw(1.,3,h,d,pose=T(0,-1.23,.0)@R(15.,22.,7.),power=.89,lines=142,focus=d,width=1.44,hue=.3)
    if i==2:lines.draw(.14,1,h,d,pose=T(0,0,-1.58)@R(13.,2.,-17.),power=1.3,lines=146,focus=d,width=1.33,hue=.3)
    if i==3:lines.draw(.84,0,h,d,pose=T(0,0,-.8)@R(12.,17.,15.)@S(1.18),power=.91,lines=110,focus=d,width=1.44,hue=.3)
    a.save(f'beauty{i}.png',bloom=.164)
