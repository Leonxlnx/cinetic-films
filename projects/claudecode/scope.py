"""Sparse picture measurements shared between drawing and decode.

Reference taps sit at fixed scattered subregions, including the inside of
controls and the outer shadow. They carry timing and level evidence. They
are not pictures. A full-pixel checksum identifies intentional exact holds.
"""
from delivery import *
import numpy as np
import zlib

ROWS=72
COLUMNS=128
TAPS=672
SEED=146864

def points(w,h):
    rng=np.random.default_rng(SEED)
    xi,yi=np.meshgrid(np.arange(COLUMNS),np.arange(ROWS))
    x=(xi+rng.uniform(.06,.94,xi.shape))*(w/COLUMNS)
    y=(yi+rng.uniform(.06,.94,yi.shape))*(h/ROWS)
    # Interleave well-separated taps instead of following the scanlines.
    d=rng.permutation(x.size)
    return np.int32(x.ravel()[d]),np.int32(y.ravel()[d])

def y709(rgb):
    x=rgb.astype(np.float32)
    y=x[...,0]*.2126+x[...,1]*.7152+x[...,2]*.0722
    return np.uint8(np.rint(y*(219./255.)+16.).clip(16.,235.))

def spans(rows,minimum=1):
    if not len(rows):return []
    first=last=rows[0]
    finished=[]
    for n in rows[1:]:
        if n!=last+1:
            if last-first+1>=minimum:finished.append((int(first),int(last)))
            first=n
        last=n
    if last-first+1>=minimum:finished.append((int(first),int(last)))
    return finished

def static_start(changes,first):
    moving=np.flatnonzero(changes)
    return int(moving[-1])+first if len(moving) else first

def compare(x):
    delta=np.abs(x['levels'][1:].astype('i2')-x['levels'][:-1].astype('i2'))
    return delta.mean(axis=1)

def coverage(y,delta,crc,frames):
    active=np.abs(np.diff(y))
    first=frames[0]
    static=[j for j in range(1,len(crc)) if crc[j]==crc[j-1]]
    holds=[[int(first+a-1),int(first+b)] for a,b in spans(static,2)]
    tiny=spans(list(frames[1:][delta[1:]<.04]),21)
    # A warning invites visual inspection. It is not a safety certification.
    swings=[(int(f),round(float(a),1)) for f,a in zip(frames[1:],active) if a>30.]
    changes=np.diff(y)
    reversals=[]
    for idx in np.where(abs(changes)>16.)[0]:
        tail=changes[idx+1:idx+9]
        if len(tail) and np.min(tail*np.sign(changes[idx]))<-16.:
            reversals.append(int(first+idx+1))
    rising=np.argsort(delta)[-18:][::-1]
    hard=[[int(frames[j]),float(round(float(delta[j]),2))] for j in rising]
    still=static_start(crc[1:]!=crc[:-1],first+1)
    return dict(holds=holds,near_holds=tiny,light_steps=swings,quick_reversals=reversals,largest_changes=hard,
                last_exact_change=int(still),y_bounds=[round(float(m),3) for m in (np.min(y),np.max(y))])

class Chronicle:
    def __init__(self,stock,phase):
        self.stock=stock
        self.phase=phase
        self.x,self.y=points(stock.w,stock.h)
        self.at=0
        self.last=None
        self.frames=np.arange(stock.start,stock.stop)
        self.levels=np.empty((stock.count,TAPS),dtype='u1')
        self.mean=np.zeros(stock.count,dtype='f8')
        self.delta=np.zeros(stock.count,dtype='f8')
        self.scroll=np.zeros((stock.count,3),dtype='f4')
        self.crc=np.empty(stock.count,dtype='u4')
        self.hist=np.zeros((stock.count,10),dtype='u2')
        self.alpha=255
    def add(self,f,frame):
        i=self.at
        s=self.stock
        assert f==self.frames[i]
        if self.phase=='source':
            pic=np.frombuffer(frame,dtype='u1',count=s.raw).reshape(s.h,s.w,4)
            sample=pic[self.y,self.x]
            self.alpha=min(self.alpha,int(np.min(sample[:,3])))
            taps=y709(sample[:,:3])
        else:
            pic=np.frombuffer(frame,dtype='u1',count=s.w*s.h).reshape(s.h,s.w)
            taps=pic[self.y,self.x]
        self.crc[i]=zlib.crc32(frame)
        self.mean[i]=np.mean(taps)
        self.levels[i]=taps[:TAPS]
        self.hist[i]=np.bincount((taps.astype('i2')*10)>>8,minlength=10)
        if self.last is not None:
            d=taps.astype('i2')-self.last.astype('i2')
            a=np.abs(d)
            self.delta[i]=np.mean(a)
            self.scroll[i]=(np.count_nonzero(a>12)/len(a),np.count_nonzero(a>32)/len(a),np.max(a))
        self.at+=1
        self.last=taps
    def finish(self):
        s=self.stock
        assert self.at==s.count
        assert self.alpha==255,self.alpha
        baseline=Path('test')/(s.name+'-'+self.phase)
        np.savez_compressed(str(baseline)+'.npz',frames=self.frames,levels=self.levels,
                  mean=self.mean,delta=self.delta,crc=self.crc,coverage=self.scroll,hist=self.hist)
        report=coverage(self.mean,self.delta,self.crc,self.frames)
        if self.phase=='source' and s.complete:
            assert len(np.unique(self.crc[STILL:]))==1,'The final lockup moved'
        if self.phase=='decode':
            report['comparison']=self.source_comparison()
        exportjson(str(baseline)+'-stops.json',report)
        return report
    def source_comparison(self):
        s=self.stock
        with np.load('test/'+s.name+'-source.npz') as source:
            x=source['levels'].astype('i2')
            y=self.levels.astype('i2')
            assert np.array_equal(self.frames,source['frames'])
            d=np.abs(x-y)
            # Ignore a two-position shoulder at either end for the shift test.
            # Only rely on cuts with meaningful changes in BOTH neighbours.
            motion=source['delta']
            use=(motion[2:-2]>1.2)&(motion[3:-1]>1.2)
            costs=[]
            for hop in (-2,-1,0,1,2):
                at=np.arange(2,s.count-2)
                error=np.abs(y[at]-x[at+hop])
                costs.append(error.mean(axis=1))
            shift=np.argmin(np.asarray(costs),axis=0)-2
            errors=np.flatnonzero(use&(shift!=0))+2
            drift=[(int(s.start+j),int(shift[j-2])) for j in errors]
            active=int(np.sum(use))
            sq=np.mean(d.astype('f4')**2)
            psnr=float(10*np.log10(219.**2/max(.000001,float(sq))))
            absolute=d.mean(axis=1)
            mean_colour=np.abs(source['mean']-self.mean)
            examine=np.argsort(absolute)[-12:][::-1]
            summary=dict(taps=TAPS,active_positions=active,offsets=drift,psnr=round(psnr,2),
                 mean_luma_error=round(float(np.mean(absolute)),3),
                 mean_level_difference=round(float(np.mean(mean_colour)),3),
                 worst=[(int(s.start+j),round(float(absolute[j]),2)) for j in examine])
            if s.complete:
                hold=self.levels[STILL:].astype('i2')
                summary['still_mean_deviation']=round(float(np.mean(np.abs(hold-hold[0]))),4)
                summary['still_max_deviation']=int(np.max(np.abs(hold-hold[0])))
            return summary

def signature(rgb):
    # All measurements here are in picture coordinates, not layout units.
    h,w=rgb.shape[:2]
    base=np.median(rgb[0:12,0:12],axis=(0,1))
    alpha=np.max(abs(rgb.astype('i2')-base.astype('i2')),axis=-1)
    yy,xx=np.where(alpha>61)
    assert len(xx)>100
    x0,x1,y0,y1=int(xx.min()),int(xx.max())+1,int(yy.min()),int(yy.max())+1
    cx=.5*(x0+x1)
    cy=.5*(y0+y1)
    # Sample colour away from the contour, with enough tolerance for 4:2:0
    # chroma on the thinnest spokes of the mark.
    red=rgb[:,:,0].astype('i2')-rgb[:,:,1].astype('i2')
    core=red>78
    assert np.count_nonzero(core)>75
    mark=np.median(rgb[core],axis=0)
    deep=np.max(rgb,axis=-1)<44
    assert np.count_nonzero(deep)>75
    ink=np.median(rgb[deep],axis=0)
    return dict(box=[x0,y0,x1,y1],fraction=[round(cx/w,6),round(cy/h,6)],centre=[cx,cy],
                background=base.tolist(),mark=mark.tolist(),type=ink.tolist())

def dry():
    # Basic analytical endpoints. No renderer, media source or decoder.
    ex=np.array([[0,0,0],[255,255,255],[217,119,87],[247,245,239],[36,35,32]],dtype='u1')
    y=y709(ex)
    assert tuple(y[:2])==(16,235)
    print('Black, white, official orange, paper, ink levels',y.tolist())
    assert spans([0,2,3,7,8,9,12],2)==[(2,3),(7,9)]
    assert static_start(np.array([1,1,1,0,0],dtype=bool),1)==3
    for s in (INK,CONTACT,PREVIEW,MASTER):
        x,z=points(s.w,s.h)
        assert np.min(x)>=0 and np.min(z)>=0 and np.max(x)<s.w and np.max(z)<s.h
        assert len(np.unique(x+z*s.w))==ROWS*COLUMNS
        print(s.name,'sampled points',len(x),'of which',TAPS,'at fixed sparse references')
if __name__=='__main__':dry()
