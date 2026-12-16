"""Other original artwork for the listener's library and discovery scene."""
from art import *
from basin import bake as swim_cover
def jam(c):
    rng=random.Random(486)
    box(c,0,0,1000,1000,linear((0,0),(1000,1000),[0xfc4a33,0xea2744,0x930a5b]))
    with save(c):
        c.rotate(-21,500,500)
        for x,y,r in [(360,533,253),(678,686,190),(594,-2,121)]:
            p=path([(x+r*.86,y-r*.67),(x+r*.34,y-1.11*r,x-r*1.14,y-r*.99,x-r*.96,y-r*.06),
                     (x-r*.79,y+r*.69,x-r*.12,y+r,x+r*.23,y+r*1.1),(x+r*.78,y+r*1.2,x+1.15*r,y-r*.35,x+r*.86,y-r*.67)],True)
            c.drawPath(p,ink(radial(x-r*.39,y-r*.49,r*1.81,[0xffd56b,0xff6a23,0xbc0852,0x24103c])))
            with save(c):
                c.clipPath(p,doAntiAlias=True)
                for i in range(68):
                    ax=rng.uniform(x-r,x+r);ay=rng.uniform(y-r,y+r)
                    oval(c,ax,ay,r*.021,r*.038,0xffe391,.88)
            for i in range(7):
                theta=rng.uniform(-2.8,-.4)
                bx=x+r*.46*cos(theta); by=y-r*.8+r*.48*sin(theta)
                poly(c,[(x-r*.21,y-r*.86),(bx,by),(x+r*.23,y-r*.64)],0x0c4635)
def breath(c):
    box(c,0,0,1000,1000,linear((210,0),(500,1000),[0x393881,0xc192cf,0xffbab4]))
    rng=random.Random(1912)
    for i in range(44):
        cloud(c,rng,rng.uniform(-155,920),rng.uniform(130,1000),rng.uniform(90,470),rng.uniform(2,42),rng.choice([0xffc7cf,0xffeadf,0x9d80b2]),rng.uniform(.24,.91))
    for j in range(13):
        bird(c,rng.uniform(76,855),rng.uniform(156,839),rng.uniform(2.,8.),rng.uniform(-26,12))
    bird(c,523,605,21,-24)
def rain(c):
    box(c,0,0,1000,1000,linear((120,0),(960,1000),[0x173737,0x4fd4ab,0xffdf8e]))
    for x,y,h,k in [(70,1050,890,-13),(380,1020,573,-22),(700,1040,663,3),(921,1070,791,15),(479,1140,1130,11)]:
        palm(c,x,y,h,k,x)
def city(c):
    sky(c,ARENA,800)
    for i in range(5):skyline(c,ARENA,839,i)
    box(c,0,805,1000,220,0x071829)
    for ax in range(-40,1200,100):
        block_light(c,ax,821,50,0xff7c4c,16)
def sun(c):
    with save(c):
        c.scale(1.9,1.9); c.translate(-310,-145)
        sky(c,POOL,540)
        for i in range(5):skyline(c,POOL,621,i)
def paint(name,fn,n):
    c,a=new_canvas(n,n)
    c.scale(n/1000,n/1000)
    fn(c)
    paper(a,5.)
    write(f'media/{name}.png',a)
if __name__=='__main__':
    guard.budget(H)
    swim_cover()
    for name,fn,n in [('jam',jam,740),('breath',breath,740),('rain',rain,540),('city',city,540),('sun',sun,540)]:paint(name,fn,n)
