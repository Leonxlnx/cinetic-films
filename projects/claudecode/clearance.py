"""Independent ink, slit and waveform geometry audit. No context or raster output."""
from layout import *
from engrave import interior,normal
from files import BEFORE
import turn
import bounds
import lightmotion
import signature

@dataclass
class PrintBox:
    name:str
    alpha:float
    corners:list
    margin:tuple
    clip:tuple
    def box(self):
        xs,ys=zip(*self.corners)
        return min(xs),min(ys),max(xs),max(ys)
    def padded(self):
        x1,y1,x2,y2=self.box()
        mx,my=self.margin
        return [(x,y) for x in (x1-mx,x2+mx) for y in (y1-my,y2+my)]

class Plates(Measure):
    def start(self,t):
        super().start(t)
        self.boxes=[]
    def _add(self,sprite,x,y,w,h,color,alpha,plane=None,r=0.,outline=0.,soft=0.,blur=(0.,0.),
             clip=FULL,gradient=None,axis=(0.,1.)):
        if alpha<.001 or w<.001 or h<.001:return
        pl=plane or self.plane
        if pl.raw(x,y)[2]<.015:return
        pts=[pl(x+dx*w,y+dy*h) for dx in (-.5,.5) for dy in (-.5,.5)]
        if isinstance(blur,InkMotion):blur=blur.bounds(x,y,w,h)
        dx=1.+soft*2.15+abs(blur[0])*.55
        dy=1.+soft*2.15+abs(blur[1])*.55
        self.boxes.append(PrintBox(self.name if sprite else '@bar',alpha,pts,(dx,dy),clip))
    def lens(self,*args,**kwargs):pass

def projected_edge(pl,y):
    # The sign faces the unprinted interior, independent of the camera's roll.
    a,b=pl.raw(.0,y),pl.raw(1880.,y)
    x,y,z=np.cross(a,b)
    left,top=pl(858.,.0)
    factor=np.sign(x*left+y*top+z)/hypot(x,y)
    return lambda u,v:(x*u+y*v+z)*factor

def local_at(pl,x,y,offset=(.0,.0,.0)):
    # Recover projected coordinates on a plane displaced along the optical axis.
    u,v,w=(a+b for a,b in zip(pl.p,offset))
    aa,bb=pl.a,pl.b
    mat=np.array(((aa[0]-x*aa[2],bb[0]-x*bb[2]),(aa[1]-y*aa[2],bb[1]-y*bb[2])))
    return np.linalg.solve(mat,[x*w-u,y*w-v])

def slit_study(c,t):
    c.start(t)
    turn.file_space(c,c.spectrum,t)
    pl=turn.code_plane(t)
    gap=turn.slit(t)
    low=projected_edge(pl,gap)
    high=projected_edge(pl,-gap)
    metrics={'frame':t}
    edge={-1.:high,1.:low}
    # Independent clearance from each adjacent line of code to the moving bevel.
    for sign,label in [(-1.,BEFORE[11]),(1.,BEFORE[12])]:
        rows=[pt for pt in c.boxes if pt.name==label and pt.alpha>.02]
        values=[-edge[sign](x,y) for item in rows for x,y in item.corners]
        if values:metrics['before' if sign<0. else 'after']=min(values)
    review=next((x for x in c.boxes if x.name==REVIEW),None)
    if review is None:return metrics
    metrics['opacity']=review.alpha
    metrics['to_bevel']=min(min(high(x,y),low(x,y)) for x,y in review.padded())
    # Match the exact plane of the signed peaks and the centre split in inset.frag.
    shape=interior(t,gap,.0)
    depth=shape['uSlot'][1]
    split,emission=shape['uSweep'][2:]
    if emission>.001:
        vector=np.asarray(normal(turn.code_camera(t)))*depth
        measured=[]
        for x,y in review.padded():
            a,b=local_at(pl,x,y)
            _,back=local_at(pl,x,y,vector)
            dy=back-b
            inside=.923*split*max(.1,gap-.5*abs(dy)-2.)
            py=abs(b+.5*dy)
            # Convert document units to a vertical projected pixel at this x.
            _,neighbor=local_at(pl,x,y+1.)
            measured.append((inside-py)/max(.0001,abs(b-neighbor)))
        metrics['to_ink']=min(measured)
        metrics['emission']=emission
    return metrics

def reading(c,t):
    c.start(t)
    turn.turn_bars(c,c.spectrum,t)
    word=next((x for x in c.boxes if x.name==READ),None)
    metrics={'frame':t}
    if not word:return metrics
    metrics['opacity']=word.alpha
    xx,yy=zip(*word.padded())
    for name in ('@bar','printed'):
        values=[]
        for b in c.boxes:
            if b==word or (b.name=='@bar')!=(name=='@bar') or b.alpha<.009:continue
            u,v,p,q=b.box()
            left,top,right,bot=b.clip
            if min(right,p)<min(xx) or max(left,u)>max(xx):continue
            values.append(max(v-max(yy),min(yy)-q)-b.margin[1])
        if values:metrics['bars' if name=='@bar' else 'source']=min(values)
    return metrics

def listen(c,t):
    c.start(t)
    bounds.play_line(c,c.spectrum,t)
    title=next((x for x in c.boxes if x.name==PLAY),None)
    metrics={'frame':t}
    if title is None:return metrics
    xx,yy=zip(*title.padded())
    peaks=lightmotion.section(bounds.play_ridge(t))
    x=peaks[0,:,:,:,0]
    y=peaks[0,:,:,:,1]
    band=(x>=min(xx)-6)&(x<=max(xx)+6)
    if band.any():metrics['to_peak']=y[band].min()-max(yy)
    metrics['opacity']=title.alpha
    return metrics

def ending(c,t):
    width=signature.width(c)
    x,s,label,a=signature.position(width,t)
    if a<.001:return {'frame':t}
    gap=label-width*.5-x-s*.5
    return {'frame':t,'opacity':a,'to_mark':gap,'to_type':gap-1.6*signature.offset(t)/signature.STYLE.margin}

def summary(rows):
    results={}
    keys=set().union(*(set(row) for row in rows))-{'opacity','frame','emission'}
    for key in sorted(keys):
        broad=[(float(row[key]),row['frame']) for row in rows if key in row]
        clear=[(float(row[key]),row['frame']) for row in rows if key in row and row.get('opacity',1.)>=.4]
        if broad:
            v,f=min(broad)
            results[key]={'minimum':round(v,2),'at':f}
            if clear:
                v,f=min(clear)
                results[key].update(visible=round(v,2),at_visible=f)
    return results

def run(tag='work'):
    c=Plates()
    data={}
    for name,fn,start,end in (('read',reading,439,531),('review',slit_study,621,849),
                              ('listen',listen,1720,1840),('end',ending,2530,2570)):
        guard.budget(ROOT,10)
        values=[fn(c,f) for f in range(start,end)]
        print(name,summary(values))
        data[name]=dict(report=summary(values),entries=[{k:round(float(v),3) for k,v in row.items()} for row in values])
    exportjson('test/clearance-'+tag+'.json',data)
    size()

if __name__=='__main__':run(*sys.argv[1:])

