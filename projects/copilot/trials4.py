from trials import *
def spine(c,n,s,col,mode):
    d,m,h,w=col
    for j in range(n):
        def pos(u,lift):
            a=pi*(u-.5)
            b=.5+.5*sin(a*2)
            v=.5+.5*cos(a*3.1)
            k=1230/n
            x=960+(u-.5)*[1130,1110,1190,1060,995,1150,660,600][mode]+[132,165,161,185,158,150,0,0][mode]
            y=540+[68,0,78,0,0,0,70,0][mode]*sin(a*2)
            q=[205+186*cos(a),105+324*u,216+124*sin(3*a),144+264*sin(.5*pi*u),290+130*cos(1.7*a),214+181*cos(a*1.52+.22),280+96*cos(a*1.65),280+151*cos(a*1.6+.12)][mode]
            x1=960+(u-.5)*1280+147-q*.82
            y1=y+s*q
            dx,dy=[(0,0),(-48,0),(-50,35),(-44,22),(-100,112),(48,57),(0,68),(100,268)][mode]
            a,b=(x,y),(x1,y1)
            if mode==6:
                angle=pi*(u-.5)
                x1=960+737*sin(angle*.85)
                y1=540+s*(62+348*cos(angle))
                dx,dy=(200+140*(.5+.5*sin(angle*2)))*s,218
                return [(x+34*lift,y),(x+dx,y+s*dy),(x1-.475*dx,y1-s*dy*.52),(x1,y1)]
            if mode==7:
                x1=960+(u-.5)*1590-121*cos(pi*(u-.5)*1.3)
                y1=540+s*(172+218*cos(pi*(u-.5)*1.13))
                dx,dy=206*sin(pi*(u-.5)*1.8),212
                return [(x,y),(x+dx,y+s*dy),(x1-.475*dx,y1-s*dy*.52),(x1,y1)]
            return [a,(mix(x,x1,.30)+dx,mix(y,y1,.30)+s*dy),(mix(x,x1,.78)-.5*dx,mix(y,y1,.70)+s*.40*dy),b]
        def sides(a,b):
            return [a[0],(*a[1],*a[2],*a[3]),b[3],(*b[2],*b[1],*b[0])]
        center=(j+.5)/n
        a,b,r=pos((j+.12)/n,0),pos((j+.89)/n,0),pos((j+.72)/n,0)
        p=.5+.5*cos(center*2*pi)
        hi=tint(h,w,p*.76)
        grad(c,sides(a,r),a[0],r[3],[d,tint(d,m,.55),m,h,hi],[0,.16,.50,.81,1],w)
        grad(c,sides(r,b),r[3],b[0],[tint(m,h,.36),m,d,tint(d,m,.42)],[0,.38,.84,1],m)
def render(mode,n1=12,n2=12,palette=0):
    surf=sk.Surface(960,540)
    c=surf.getCanvas()
    c.clear(0xff000000|BG);c.scale(.5,.5)
    for n,s,col in zip([n1,n2],[-1,1],palettes[palette]):
        spine(c,n,s,col,mode)
    return Image.fromarray(surf.makeImageSnapshot().toarray()[:,:,[2,1,0]])
if __name__=='__main__':
    out=Image.new('RGB',(960,1080))
    for mode in range(8):
        budget(ROOT)
        im=render(mode,palette=mode%2)
        out.paste(im.resize((480,270),Image.Resampling.LANCZOS),(mode%2*480,mode//2*270))
    out.save(ROOT/'research/arch-d.jpg',quality=97,subsampling=0)
