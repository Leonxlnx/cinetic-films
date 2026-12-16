from phone import *
from city import City
a=Lens(960)
phone=Phone(a)
city=City(a)
for i,(t,h,aim,tilt) in enumerate([(-2.,8.,(320,965),(22,-18,9)),(-.2,3.83,(320,1089),(11,-6,3)),(0,3.83,(320,1089),(11,-6,3)),(.11,3.83,(320,1089),(11,-6,3)),(.5,3.83,(320,1089),(11,-6,3)),(.62,2.3,(440,1088),(4,-4,2))]):
    budget(HERE)
    a.begin()
    city.draw(.1,lookat((.0,2.16,12),(0,1.8,0)),5,12,power=.67)
    a.rack(radius=41,distance=5.,boost=1.68)
    phone.draw(t,0.,aim=aim,tilt=tilt,height=h)
    a.save(f'phone{i}.png',bloom=.1)
