"""Read the actual little red flag in the decoded picture.

The lens determines the height of the ruler. Within those rows, search the
entire screen for the printed flag. Compare its independent horizontal position
with the point in the record playing at the centre of the video exposure.
"""
from delivery import *
import numpy as np
from clocking import position_at,LENGTH,BEAT,stamp
import replay
import opening

DEMO=range(355,391)
SONG=range(replay.FIRST,replay.AGAIN+1)
ACCENTS=(359,390,1860,1931,1946,1947,2014,2063,2098,2127,2148,2171,2207,2208,2295)

def witness(f):
    if f in DEMO:
        p=opening.fraction(f)
        pl=opening.flat
    elif f in SONG:
        p=position_at(f)
        pl=replay.overhead(f,160.+1600.*p)
    else:return
    caret=160.+p*1600.
    # This is the flat shoulder of the tab, below its upper terminal but
    # safely before the taper intersects either edge.
    x,y=pl(caret,296.5)
    sx=.5*(pl(caret+1.,296.5)[0]-pl(caret-1.,296.5)[0])
    sy=.5*(pl(caret,297.5)[1]-pl(caret,295.5)[1])
    return p,x,y,sx,sy

def rows(centre,height,scale,h):
    # Marked 4:2:0 left in the file. Chroma row j covers luma rows 2j, 2j+1.
    cy=centre*scale
    half=height*scale*.43
    first=max(0,round(.5*(cy-half)))
    last=min(h//2,round(.5*(cy+half)))
    return first,last

def reading(y,cr,scale,sx):
    # The surface can be red too when the pickup is raised. Prefer saturated
    # darker red to yellow-white reflections. Search horizontally without an
    # expected x. Small residuals are measured only after this decision.
    h,w=cr.shape
    dark=np.clip((214.-y)*.0115,.04,1.)
    signal=np.maximum(.0,cr-143.)*dark
    pitch=max(2,int(round(11.*sx*scale)))
    total=signal.mean(axis=0)
    # The odd symmetric window has no half-cell bias for an even tab width.
    kernel=2*max(1,pitch//2)+1
    average=np.convolve(total,np.full(kernel,1./kernel),mode='same')
    winner=int(np.argmax(average))
    d=np.arange(w)-winner
    nearby=np.abs(d)<max(pitch+1,4)
    floor=np.quantile(total[nearby],.12)
    strength=np.maximum(total-float(floor),0.)
    peak=strength[nearby]
    mass=float(peak.sum())
    if mass<.01:return None
    centre=float(np.dot((np.arange(w)[nearby]*2.+.5)/scale,peak)/mass)
    outside=np.abs(d)>kernel*1.25
    rival=float(np.max(average[outside])) if outside.any() else .0
    return centre,float(average[winner]),rival,mass

def inspect(f,w,h,access):
    expected=witness(f)
    if expected is None:return
    p,x,y,sx,sy=expected
    scale=w/W
    lo,hi=rows(y,12.*sy,scale,h)
    moment=p*BEAT*LENGTH
    item=dict(frame=int(f),phase=round(float(p),8),clock=stamp(moment),
              expected=[round(float(t),4) for t in (x,y)],scale=round(float(sx),4),
              band=[int(2*lo),int(2*hi)])
    if lo>=hi:
        item['condition']='off screen'
        return item
    y_,cr=access(lo,hi)
    found=reading(y_,cr,scale,sx)
    if found is None:
        item['condition']='no pigment'
        return item
    observed,best,next_best,mass=found
    error=observed-x
    # Error expressed in source time along the ruler at the measured scale.
    # During a reverse drag the direction of playback is intentionally signed.
    msec=error/sx*(BEAT*LENGTH*1000./1600.)
    item.update(observed=round(float(observed),4),error=round(float(error),4),
                ms_along_ruler=round(float(msec),4),ink=round(best,3),
                competitor=round(next_best,3),integral=round(mass,3))
    if best<9. or best<next_best*1.19:item['condition']='weak contrast'
    elif abs(msec)>1000./FPS:item['condition']='displaced'
    else:item['condition']='read'
    return item

def decoded(f,w,h,raw):
    def access(low,high):
        # Keep the Y and Cr row geometry exactly as decoded. No RGB round trip.
        y=np.frombuffer(raw,'u1',w*h).reshape(h,w)
        cr=np.frombuffer(raw,'u1',w*h//4,offset=w*h*5//4).reshape(h//2,w//2)
        a=y[2*low:2*high,::2].astype('f4')
        b=cr[low:high].astype('f4')
        return .5*(a[::2]+a[1::2]),b
    return inspect(f,w,h,access)

def source(f,w,h,raw):
    def access(low,high):
        rgb=np.frombuffer(raw,'u1').reshape(h,w,4)[2*low:2*high,:,:3].astype('f4')
        y=rgb[:,:,0]*.2126+rgb[:,:,1]*.7152+rgb[:,:,2]*.0722
        cr=128.+(224./255.)*(rgb[:,:,0]-y)/1.5748
        m=.5*(cr[::2]+cr[1::2])
        c=m[:,::2]*.5+m[:,1::2]*.25
        c[:,1:]+=m[:,1:-1:2]*.25
        c[:,0]+=m[:,0]*.25
        luma=(y[::2,::2]+y[1::2,::2])*.5*(219./255.)+16.
        return np.rint(luma),np.rint(c)
    return inspect(f,w,h,access)

def summary(rows):
    if not rows:return {}
    readable=[r for r in rows if r.get('condition')=='read']
    deltas=np.asarray([r['ms_along_ruler'] for r in readable],dtype='f4')
    eligible=len(deltas)
    summary=dict(total=len(rows),read=eligible,
        inspect=[r['frame'] for r in rows if r.get('condition')!='read'],
        landmarks=[r for r in rows if r['frame'] in ACCENTS])
    if eligible:
        summary.update(median_ms=round(float(np.median(np.abs(deltas))),3),
            maximum_ms=round(float(np.max(np.abs(deltas))),3),
            bias_ms=round(float(np.mean(deltas)),3))
    return summary

class Register:
    def __init__(self,stock):
        self.stock=stock
        self.list=[]
    def add(self,f,frame):
        if f in SONG or f in DEMO:
            item=decoded(f,self.stock.w,self.stock.h,frame)
            self.list.append(item)
    def finish(self):
        if not self.list:return {}
        report=summary(self.list)
        exportjson('test/'+self.stock.name+'-tab.json',dict(summary=report,readings=self.list))
        return report

def geometry():
    # Coordinates only. No context or raster.
    poses=[witness(f) for f in (*DEMO,*SONG)]
    table=np.asarray(poses)
    print('p, x, y, horizontal scale, vertical scale')
    print(table.min(axis=0),table.max(axis=0))
    for f in ACCENTS:
        p,x,y,sx,sy=witness(f)
        assert 0.<p<1. and sx>.0 and sy>.0
        print(f,stamp(p*LENGTH*BEAT),*(round(v,3) for v in (x,y,sx,sy)))
    assert np.all(table[:,1:3]>0.)

def study(tag,width='1920'):
    # Isolated examples chosen to span magnifications, pressure and display.
    w=int(width)
    c=replay.Canvas(w)
    a=replay.Spectrum(c)
    log=[]
    from proofs import make_grid
    from PIL import Image,ImageDraw
    try:
        sections=[]
        for f in ACCENTS:
            guard.budget(ROOT,10)
            c.start(f)
            replay.show(c,a,f)
            raw=c.bytes()
            item=source(f,*c.shape,raw)
            log.append(item)
            print(f,item['condition'],'found',item.get('observed'),'error',item.get('error'),
                  'ms',item.get('ms_along_ruler'),'signal',item.get('ink'),'other',item.get('competitor'))
            plate=Image.frombytes('RGBA',c.shape,raw).convert('RGB')
            x,y=item['expected']
            left=min(w-306,max(0,round(x*w/W)-153))
            top=min(plate.height-112,max(0,round(y*w/W)-56))
            patch=plate.crop((left,top,left+306,top+112))
            pen=ImageDraw.Draw(patch)
            for py in item['band']:
                pen.line((0,py-top,14,py-top),fill=(156,64,55))
                pen.line((292,py-top,305,py-top),fill=(156,64,55))
            for p,name in ((x,'#333333'),(item.get('observed',-400.),'#00a269')):
                xpos=round(p*w/W)-left
                pen.line((xpos,1,xpos,13),fill=name,width=2)
            sections.append(patch)
        make_grid(sections,3).save('proof/'+tag+'.png',compress_level=2)
        exportjson('test/'+tag+'.json',dict(summary=summary(log),readings=log))
        c.gpu()
    finally:
        c.release()

if __name__=='__main__':
    if len(sys.argv)==1:geometry()
    else:study(*sys.argv[1:])
