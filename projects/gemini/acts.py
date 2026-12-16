"""Every concert treatment and every product state read the same CSV."""
from instrument import *
BASS=0x071847
COBALT=0x164AFE
CREAM=0xFBFAF1
INK=0x0F121B
RED=0xFF4424
SUN=0xFFF579
HUSH=0x09351B
MINT=0xCAFF92
FAMILIES=(ANTON,WIDE,WIDE)
WIDTHS=(100,122,87)
TRACK=(-.002,-.047,-.044)
ANGLE=(-.05,.0,-.076)
GATE=(1544.,512.),(1708.,301.),(1635.,361.)
def unit(c):return tuple(q/255. for q in rgb(c))
def masthead(c,i,front=W,stroke=.0,k=1.):
    w,h=GATE[i]
    words=ROWS[i][ACT].split(' ')
    def m(word):
        q,em,advance=shape(word,FAMILIES[i],900,TRACK[i],WIDTHS[i])
        b=q.computeTightBounds()
        return b.width()/em
    gap=(75.,94.,84.)[i]
    sizes=a([m(word) for word in words])
    remaining=w-gap
    left=960.-.5*w*k
    for word,ratio in zip(words,sizes/sizes.sum()):
        span=remaining*ratio*k
        block(c,word,left+.5*span,540.,span,h*k,front,900,FAMILIES[i],WIDTHS[i],TRACK[i],
              slant=ANGLE[i],stroke=stroke)
        left+=span+gap*k
def information(c,i,front=W,variant=0):
    t,word,place=ROWS[i]
    # Time and stage share a baseline that will become the horizontal row.
    pos=(903.,816.,851.)[i]
    l=960.-GATE[i][0]*.5
    r=1920.-l
    span=measure(t,103.,770,-.051,WIDE,121)
    showtime(c,t,l,pos,103.,span,front)
    label(c,place,r,pos,103.,770,front,track=ROOM_TRACKS[i],family=WIDE,width=112,align=1.)
    a0=l+span+38.
    a1=r-measure(place,103.,770,ROOM_TRACKS[i],WIDE,112)-38.
    for j in range(4):rr(c,a0,pos-27.+j*17.,a1-a0,3.8,.0,front)
def artwork(c,i):
    masthead(c,i)
def plate(i,n):
    p,c=sheet(n=n);artwork(c,i)
    title=alpha(p)[:,:,0]
    p,c=sheet(n=n);information(c,i)
    details=alpha(p)[:,:,0]
    p,c=sheet(n=n);masthead(c,i,stroke=3.6)
    contour=alpha(p)[:,:,0]
    p,c=sheet(n=n);masthead(c,i,stroke=12.)
    hard=alpha(p)[:,:,0]
    return np.dstack((title,details,contour,hard))
def poster(s,i,t,variant=0,target=None,live=0):
    key=('act',i)
    if key not in s.bank:
        s.bank[key]=s.texture(plate(i,2. if s.fine else 1.))
    s.grain=1.
    s.screen(target or s.color,'concert.glsl',dict(ink=s.bank[key]),act=i,phase=t,variant=variant,live=live)
def programme(s,t,jitter=(.0,.0)):
    s.start(t,jitter)
    def draw(number,target):
        origin=[3.067,5.921,.0][number]
        poster(s,number,t-origin,target=target,live=1)
    if 2.438<=t<3.121 or 5.722<=t<6.304:
        cut=int(t>=5.)
        if 'crossing' not in s.bank:
            s.bank['crossing']=[s.target(s.size),s.target(s.size)]
        before,after=s.bank['crossing']
        draw(ORDER[cut],before);draw(ORDER[cut+1],after)
        s.screen(s.color,'joint.glsl',dict(fromPlate=before.color_attachments[0],
                 toPlate=after.color_attachments[0]),cut=cut,edge=t)
    else:draw(2 if t<2.438 else 0 if t<5.722 else 1,s.color)
def expose(s,i,t,jitter=(.0,.0),variant=0):
    s.start(t,jitter);poster(s,i,t,variant)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='act')
    parser.add_argument('--variant',type=int,default=0)
    parser.add_argument('--only',type=int,default=-1)
    args=parser.parse_args()
    base=time.monotonic();s=Stage(args.width)
    for i in ORDER:
        if args.only!=-1 and i!=args.only:continue
        for t in args.times or [1.73]:
            guard.budget(D);s.frame();expose(s,i,t,variant=args.variant);s.resolve(1.)
            Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{i}-{t:g}.png')
            print(i,t,round(time.monotonic()-base,2),flush=True)

