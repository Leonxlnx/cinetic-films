from core import *
a=Lens(800)
print(a.ctx.info['GL_RENDERER'])
p=Pods(a)
for j,(yangle,key,warm,cool) in enumerate([(0,1,0,0),(90,1,0,0),(-90,1,0,0),(180,1,0,0),(27,.64,1,0),(-36,.86,0,1)]):
    budget(HERE)
    a.begin(cool-warm)
    p.draw({i:ear(i,x=1.6*(2*i-1),ry=yangle*(1-2*i)) for i in [0,1]},4.6,key=key,warm=warm,cool=cool)
    a.save(f'look{j}.png')
for j,v in enumerate([0,1]):
    a.begin()
    p.draw(case(T(0,.95,0)@R(18,9,0),v),7.2)
    a.save(f'case{j}.png')
