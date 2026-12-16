"""Exposure choices at the rotation where samples become projected code rows.

Trace projected endpoints without drawing them. Four alternate still exposures
at the same four art positions test a global camera trail against individual
samples of moving endpoints. There is deliberately no moving output.
"""
from proofs import *
import turn
import gc

# Poses scattered at the outset of the turn, extension of first source cells,
# separation of the two prints, and appearance of the leading line.
FRAMING={426:(756,433),435:(534,364),440:(1131,734),445:(987,547)}

def segment(i,t):
    # The physical studio pencil test independently evaluates the two visible
    # extremities. A bar may become a row, depart the crop or resolve as paper.
    if not i:return None
    h=turn.zoom(t)
    player=turn.player_pose(t)
    at=turn.M+i
    up,down=turn.PEAKS[at]
    total=(up+down)*201.*h
    anchor=turn.CY+(down-up)*100.5
    x,y=player(160.+turn.PITCH*(at+.5),anchor)
    row=7+i if i>0 else 8+i
    text=turn.BEFORE[row] if 0<=row<len(turn.BEFORE) else ''
    length=max(8.,cells(text,44.))
    sign=1. if i>0 else -1.
    tx=186.+.45*abs(i)*ramp(452.,512.,t)
    ty=537.+i*60.+sign*(68.+21.*ramp(448.,517.,t))
    p=turn.code_slot(t,i)
    x=lerp(x,tx+length*.5,p)
    y=lerp(y,ty,p)
    scale=lerp(total,length,p)
    width=lerp(turn.PITCH*.72*h,2.5,p)
    angle=(turn.rotation(t)-90.)*(1.-p)
    alpha=1.-ramp(.79,.957,p)
    offset=54.*(1.-p)
    front=lerp(-185.,max(1810.,tx+length+130.),wind(.34,.935,p,.46,1.96))
    first=front+14.
    if text and p>.32:first=front+44.*50./83.+12.
    begin=0.
    if p>.32:begin=max(.0,(first-x)/max(.04,cos(radians(angle)))+.5*scale)
    if alpha<.005 or begin>=scale:return None
    pl=flat.shift(x,y).rotate(angle)
    return np.asarray([pl(begin-.5*scale,0.),pl(.5*scale,0.),pl(begin*.5,0.)]),width,alpha,angle

def trace():
    stations=[]
    records={}
    for f in range(421,462):
        samples=[]
        for i in [*range(-27,0),*range(1,28)]:
            now=segment(i,float(f))
            pre=segment(i,f-.15)
            post=segment(i,f+.15)
            if now is None or pre is None or post is None:continue
            base,width,alpha,angle=now
            travel=(post[0]-pre[0])/.30
            # Estimate the current global angular and zoom blur from the same
            # geometry but without the independent rate of the moving tips.
            z=velocity(turn.zoom,f,1.)/turn.zoom(f)*(1.-ramp(428.,451.,f))
            q=radians(velocity(turn.rotation,f,1.))
            dx,dy=velocity(turn.zoom_x,f,1.),velocity(turn.zoom_y,f,1.)
            normal=(-sin(radians(angle)),cos(radians(angle)))
            for j,(x,y) in enumerate(base):
                if not(-.5*width<x<W+.5*width and -.5*width<y<H+.5*width):continue
                vx,vy=travel[j]
                u=x-turn.zoom_x(f)
                v=y-turn.zoom_y(f)
                active=ramp(0.,410.,hypot(u,v))
                lens=(dx+z*u-q*v)*active,(dy+z*v+q*u)*active
                absdiff=hypot(vx-lens[0],vy-lens[1])
                dv=normal[0]*(vx-lens[0])+normal[1]*(vy-lens[1])
                samples.append((f,i,j,x,y,width,alpha,hypot(vx,vy),absdiff,abs(dv)))
        if not samples:continue
        row=np.asarray(samples,dtype='f8')
        high=np.argsort(row[:,8])[::-1][:3]
        short=np.argsort(row[:,9])[::-1][:3]
        records[f]=dict(beats=len(samples),tips=row[high].round(2).tolist(),across=row[short].round(2).tolist())
        stations.append((f,len(samples),*np.median(row[:,7:],axis=0),
                         *np.max(row[:,7:],axis=0),*np.max(row[:,8:]/row[:,5:6],axis=0)))
    return records,np.asarray(stations,dtype='f8')

class Reduce:
    def __init__(self,c,amount):
        self.parent=c
        self.amount=amount
    def lens(self,line,move,spot,**opts):
        self.parent.lens(line,tuple(a*self.amount for a in move),spot,**opts)

def design(c,a,f,option,sculpt=False):
    if sculpt:
        if sculpt==2:
            if option==0:
                c.shutter(lambda q,dt:turn.turn_bars(c,a,q,f-.129),f,.282,n=11)
                turn.optics(c,f,.081)
            elif option==1:turn.exposed_roll(c,a,f,.260,.456,7)
            elif option==2:turn.exposed_roll(c,a,f)
            else:turn.exposed_roll(c,a,f,.384,.50,11)
            return
        # A limb of the moving capsule can outrun its width by 25x. Preserve
        # the same clear paper at the terminal end during the exposure.
        n=(9,11,13,13)[option]
        compression=ramp(431.,439.,f)
        amount=(.255,.270,.343,.440)[option]
        span=lerp(.353,amount,compression)
        lag=(.0,.38,.485,.5)[option]
        when=None if option==0 else f-span*lag
        c.shutter(lambda q,dt:turn.turn_bars(c,a,q,when),f,span,n=n)
        turn.optics(c,f,.073)
        return
    if option==0:
        turn.turn_bars(c,a,f)
        turn.optics(c,f)
        return
    if option==1:span,n,g=.34,9,.0
    if option==2:span,n,g=.22,7,.35
    if option==3:
        s=wind(431.,447.,f,.55,2.3)
        span,n,g=.358-.159*s,13,.084
    c.shutter(lambda q,dt:turn.turn_bars(c,a,q),f,span,n=n)
    turn.optics(Reduce(c,g),f)

def gauge(c,a,tag):
    poses=[]
    captures=[]
    metrics=[]
    for f in (421,422,423):
        copies=[]
        for shot in (turn.player_macro,turn.turn_bars):
            c.start(f)
            shot(c,a,f)
            turn.optics(c,f)
            rgb=c.image()
            copies.append(np.asarray(rgb,dtype='i2'))
            if f==422:
                captures.append(rgb.crop((752,385,1168,695)))
                poses.append(rgb.resize((416,234),Image.Resampling.LANCZOS))
        delta=abs(copies[1]-copies[0])
        mismatched=np.max(delta,axis=2)>28
        count=np.count_nonzero(mismatched)
        peak=np.unravel_index(delta.argmax(),delta.shape)
        item=dict(f=f,error=round(float(delta.mean()),3),high=int(np.quantile(delta,.999)),
                  outliers=int(count),worst=[int(v) for v in peak])
        if f==422:
            aside=Image.fromarray(np.uint8(np.minimum(delta*9,255)))
            captures.append(aside.crop((752,385,1168,695)))
            poses.append(aside.resize((416,234),Image.Resampling.LANCZOS))
        metrics.append(item)
    print('Handoff while pivoting',metrics)
    exportjson('test/'+tag+'-handoff.json',metrics)
    make_grid(poses,3).save('proof/'+tag+'-handoff.png',compress_level=2)
    make_grid(captures,3).save('proof/'+tag+'-tip.png',compress_level=2)

def art(tag,sculpt=False):
    c=Canvas(W)
    a=Spectrum(c)
    prints=[]
    crop=[]
    elapsed={}
    if sculpt==2:
        picks={435:(1409,326),437:(174,742),440:(931,692),443:(1114,278)}
    elif sculpt:
        gauge(c,a,tag)
        picks={437:(1003,836),440:(931,692),443:(1114,278)}
    else:
        picks=FRAMING
    for f,(cx,cy) in picks.items():
        guard.budget(ROOT,10)
        values=[]
        for j in range(4):
            start=time.perf_counter()
            c.start(f)
            design(c,a,f,j,sculpt)
            pic=c.image()
            values.append(round(time.perf_counter()-start,4))
            prints.append(pic.resize((352,198),Image.Resampling.LANCZOS))
            crop.append(pic.crop((cx-173,cy-109,cx+173,cy+109)))
        elapsed[f]=values
    print('Costs in seconds',elapsed)
    c.gpu()
    c.release()
    del c,a
    gc.collect()
    make_grid(prints,4).save('proof/'+tag+'.png',compress_level=2)
    make_grid(crop,4).save('proof/'+tag+'-native.png',compress_level=2)

def printed(tag):
    results,summary=trace()
    np.savetxt('test/'+tag+'.csv',summary,delimiter=',',fmt='%.3f',
        header='f,n,motion-med,lensdiff-med,normaldiff-med,motion-hi,lensdiff-hi,normaldiff-hi,ratio-hi,normal-ratio-hi')
    exportjson('test/'+tag+'.json',results)
    print('f, n, medians, max speed, lens difference, width-axis difference, ratios per thickness')
    for f,r in zip(summary[:,0],summary):
        if f in (421,424,426,428,430,432,434,436,438,440,442,444,446,448,450,452):print(r.round(1).tolist())
    for i in (5,6,7,9):
        j=summary[:,i].argmax()
        print('maxima',i,'f',int(summary[j,0]),'value',round(summary[j,i],2))

if __name__=='__main__':
    printed(sys.argv[1])
    if not 'dry' in sys.argv:
        art(sys.argv[1],2 if 'tips' in sys.argv else 'sculpt' in sys.argv)

