from trials import *
def spine(c,n,s,col,mode):
    d,m,h,w=col
    for j in range(n):
        def pos(u,lift):
            a=pi*(u-.5)
            b=.5+.5*sin(a*2)
            v=.5+.5*cos(a*3.1)
            x=960+(u-.5)*[920,1150,660,980,920,920,750,600][mode]
            y=540+[68,0,85,0,0,0,62,0][mode]*sin(a*2)
            if mode==0:
                x1=960+(u-.5)*1370-110*sin(a*2)
                y1=y+s*(160+209*v+27*lift)
                dx,dy=200*cos(a*2.7),280
            if mode==1:
                x1=960+700*sin(a*.84)
                y1=y+s*(105+314*v+34*lift)
                dx,dy=-230*sin(a*1.72),220
            if mode==2:
                x1=960+705*sin(a*.85)
                y1=540+s*(62+348*cos(a)+32*lift)
                dx,dy=(200+140*b)*s,218
            if mode==3:
                x1=960+(u-.5)*1140+200*cos(a*2)
                y1=540+s*(272+142*b+42*lift)
                dx,dy=-204,168
            if mode==4:
                x1=960+(u-.5)*1110-230*sin(a*2.3+.38)
                y1=540+s*(295+132*b+39*lift)
                dx,dy=330*s,188
            if mode==5:
                x1=960+(u-.5)*1150-250*cos(a*2.3+.38)
                y1=540+s*(252+136*v+52*lift)
                dx,dy=248*cos(a*2),134
            if mode==6:
                x1=960+(u-.5)*1230+148*s*sin(a*1.75)
                y1=540+s*(242+133*v+52*lift)
                dx,dy=310*cos(a*2.1)*s,212
            if mode==7:
                x1=960+(u-.5)*1630-121*cos(a*1.3)
                y1=540+s*(172+218*cos(a*1.13)+42*lift)
                dx,dy=206*sin(a*1.8),212
            return [(x+34*lift,y),(x+dx,y+s*dy),(x1-.475*dx,y1-s*dy*.52),(x1,y1)]
        def sides(a,b):
            return [a[0],(*a[1],*a[2],*a[3]),b[3],(*b[2],*b[1],*b[0])]
        center=(j+.5)/n
        a,b,r=pos(j/n,0),pos((j+1)/n,0),pos(center,1)
        p=.5+.5*cos(center*2*pi)
        hi=tint(h,w,p*.76)
        grad(c,sides(a,r),a[0],r[3],[d,tint(d,m,.35),m,h,hi],[0,.16,.50,.81,1],w)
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
    out.save(ROOT/'research/arch-b.jpg',quality=97,subsampling=0)
