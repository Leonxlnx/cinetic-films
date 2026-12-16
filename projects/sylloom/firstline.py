"""An opening written on the music's backbeat. A possessive survives
the change of surface. The two words around it hand the eye to the kick."""
from opening import home,first,sentence2,gate
from signature import *
from sentence import *


def starter(c,t):
    p,q,r=badge()
    xhat=(p.computeTightBounds().centerX()+q.computeTightBounds().centerX())*.5
    if t<15:
        # Rounded ends move from beyond the film edge back into the sign.
        # The two diagonal endpoints are raised on separate clocks.
        for i,(piece,col,w) in enumerate([(p,LILAC,0),(q,YOLK,1)]):
            b=piece.computeTightBounds()
            s=1+1.25*(1-u(t,-3+w,9+w))
            sign=1-i*2

            phase=1-u(t,-2,10)
            end=1-u(t,-1,9+i)
            crossx=phase*192
            with local(c,xhat+crossx-sign*16*phase,-29*sign*phase,s):
                c.translate(-xhat,0)
                if end>.0001:
                    if i==0:
                        x=b.right()-13
                        y=b.top()+9.8
                    else:
                        x=b.left()+12
                        y=b.bottom()-9.8
                    length=885*end
                    shift=90*phase*sign
                    p0=curve((x,y),(x+length*.23*sign,y,x+length*.24*sign,y+shift,x+length*.56*sign,y+shift),(x+length*sign,y+shift))
                    line(c,p0,col,19.5*clamp(end*7))
                paint(c,piece,col)
    else:
        paint(c,p,LILAC);paint(c,q,YOLK)
    if t>=7:
        g=land(t,7,23,2.22)
        with local(c,-12*(1-g),0):silk_gate(c,r,g,SNOW,LILAC,1,86)

def throw(c,t):
    _,ph,left,right=first()
    (x,y),size,frames,offset=home(t)
    with local(c,960,540,size/131):
        with local(c,x,y):
            starter(c,t)
            with local(c,offset,-ph.cy):
                for i,(p,k)in enumerate(zip(ph.am,frames)):
                    if i==4 and t<63:
                        # Complete the release on the actual read frame.
                        # No bounce or camera drift under the next accent.
                        q=u(t,k-9,k)
                        b=p.path.computeTightBounds()
                        tint=blend(LILAC,SNOW,u(t,k,k+10))
                        if q>.001:
                            mod(c,p.path,0,.36*b.height()*(1-q),1,.82+.18*q,col=tint,alpha=q)
                    elif i==4 and t>84:
                        # The third beat passes through the ink alone.
                        # The contours stay still for 65 full positions.
                        for j,item in enumerate(ph.L.parts[-6:]):
                            d=beat(t,91+2*j,7,8)
                            paint(c,item.path,blend(SNOW,LILAC,d))
                    elif i==2 and t>50:
                        strips(c,p.path,t,61,SNOW,YOLK,10)
                    elif i==3 and t>60:
                        strips(c,p.path,t,66,SNOW,YOLK,5)
                    elif i==4 and t>63:
                        strips(c,p.path,t,73,SNOW,YOLK,10)
                    else:breath(c,p.path,t,k,SNOW,LILAC,(0,1,0,4,1)[i])

def open_sheet(c,t):
    # The paper opens along both angled cuts in “your”.
    b,ph,lo,hi=first()
    (ox,_),size,frames,offset=home(125)
    px=ph.am[1].cx
    new=phrase('to the beat of your music.',126,466,-.036)
    sx=size/131
    oldx=960+(ox+offset+px)*sx
    newx=960-new.cx+new.am[4].cx
    hold=shape('your',131,468,-.032)
    q=u(t,113,139)
    cx=lerp(oldx,newx,q)
    cy=lerp(540+sx*(ph.am[1].cy-ph.cy),540+new.am[4].cy-new.cy,q)
    gain=lerp(size,126,q)

    # Outgoing side follows the moving anchor until covered.
    with local(c,cx,cy,gain/131):
        hide=u(t,109,130)
        with local(c,-px-offset,ph.cy-ph.am[1].cy):
            for path,col in zip(b,(LILAC,YOLK,SNOW)):
                mod(c,path,-47*hide,0,col=col)
        with local(c,-px,-ph.am[1].cy):
            for i,p in enumerate(ph.am):
                if i==1:continue
                mod(c,p.path,55*hide*(1 if i>1 else -1),0,col=SNOW)
    # Cover reaches the word first, expands out on the music pickup.
    slabs=[]
    for i,col in enumerate((YOLK,LILAC,PAPER)):
        p=u(t,108+2*i,133+2*i)
        half=lerp(0,1770,p)
        if p>0:
            s=stripe_gate(cx-half,cx+half,-10,1090,cy,.5)
            slabs.append(s)
            paint(c,s,col)
    if len(slabs)==3:
        with mask(c,slabs[-1]):
            with local(c,cx-new.am[4].cx,cy-new.am[4].cy):
                for i,p in enumerate(new.am):
                    if i==4:continue
                    k=[141,138,135,132,0,142][i]
                    breath(c,p.path,t,k,INK,PURPLE,(0,1,2,4,3,0)[i])
    # Reset just the shared glyph's ink across the gate.
    placed=tx(hold.centered(0,0),cx,cy,gain/131)
    paint(c,placed,SNOW)
    if slabs:
        with mask(c,slabs[0]):paint(c,placed,INK)

def opening(c,t):
    if t<109:
        wash(c,INK)
        throw(c,t)
    elif t<149:
        wash(c,INK)
        open_sheet(c,t)
    else:
        wash(c,PAPER)
        sentence2(c,t)
        if t>=205:return gate(c,t)
if __name__=='__main__':still(lambda c:opening(c,int(sys.argv[1])),f'first-{sys.argv[1]}.png')
