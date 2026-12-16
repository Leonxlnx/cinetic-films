"""Check contrast and timing of the actual letters over the decoded edit.

A single design still and the same composition without that line establish
where the ink and the spaces between letters fall. Track those tiny groups of
points over the intended projection on the full clock. This is a measurement
of visible typesetting, not OCR. The log preserves the planned words and the
measured range separately.
"""
from delivery import *
import numpy as np
from scope import spans

ANCHORS=(28,116,262,476,786,1274,1686,1774,2640)
SEED=60415
SAMPLES_PER_LAYER=384
BANK=Path('test/letters.npz')
PROPERTIES=Path('test/letters.json')

def pair(c,a,row,where):
    import reader
    from scipy.ndimage import distance_transform_edt
    f=row['reference']
    plate,base=reader.read_line(c,a,f,row['line'])
    # Work in the same display code space as the Y plane of the film.
    difference=(reader.ordinates(plate)-reader.ordinates(base))*(219./255.)
    rough=np.abs(difference)
    strongest=np.unravel_index(rough.argmax(),rough.shape)
    sign=1. if difference[strongest]>0 else -1.
    top=float(rough.max())
    ys,xs=np.where(rough>max(12.,.11*top))
    assert len(ys)>600 and top>60.,(f,top,len(ys))
    left=max(0,int(xs.min())-3)
    right=min(W,int(xs.max())+4)
    head=max(0,int(ys.min())-3)
    foot=min(H,int(ys.max())+4)
    crop=difference[head:foot,left:right]*sign
    core=distance_transform_edt(crop>top*.48)
    paper=distance_transform_edt(crop<top*.047)
    # Interior strokes and nearby clear spaces. A small gap excludes pixels
    # directly on a contour, where chroma sampling and lens position matter.
    points=(np.column_stack(np.where((core>=1.8)&(crop>top*.67))),
            np.column_stack(np.where((paper>=3.4)&(paper<8.5))))
    rand=np.random.default_rng(SEED+f)
    x,y,w,h=where
    taps=[]
    for group in points:
        assert len(group)>=80,(f,len(group))
        idx=rand.choice(len(group),SAMPLES_PER_LAYER,replace=len(group)<SAMPLES_PER_LAYER)
        v,u=group[idx].T
        taps.append(np.array([((u+left+.5)-x)/w,((v+head+.5)-y)/h]).T)
    return np.asarray(taps,dtype='f4'),sign,top,[len(g) for g in points],plate

def bilinear(im,u,v):
    width=im.shape[1]
    height=im.shape[0]
    x=np.clip(u,0.,width-1.0001)
    y=np.clip(v,0.,height-1.0001)
    i,j=x.astype('i4'),y.astype('i4')
    dx,dy=x-i,y-j
    return ((1.-dx)*im[j,i]+dx*im[j,i+1])*(1.-dy)+((1.-dx)*im[j+1,i]+dx*im[j+1,i+1])*dy

def signal(luma,where,coords,sign,scale):
    x,y,w,h=where
    u=(x+w*coords[...,0])*scale-.5
    v=(y+h*coords[...,1])*scale-.5
    fg,bg=bilinear(luma,u,v)
    # Use quantiles only to diagnose loss of the thinner strokes.
    baseline=float(np.median(bg))
    d=(fg-baseline)*sign
    return np.array([np.median(d),np.quantile(d,.17),np.mean(d>20.),baseline],dtype='f4')

def prepare(tag='release'):
    from reader import Witness,ordinates
    from replay import Spectrum
    from story import edit
    editorial()
    rectangles=readjson('test/positions-'+tag+'.json')
    clock=np.full(FRAMES,-1,dtype='i2')
    poses=np.full((FRAMES,4),np.nan,dtype='f4')
    script=[r for r in edit() if r.get('line')]
    assert len(script)==len(ANCHORS)
    rows=[]
    markers=[]
    tones=[]
    c=Witness(W)
    a=Spectrum(c)
    try:
        for i,(r,f) in enumerate(zip(script,ANCHORS)):
            guard.budget(ROOT,10)
            start,stop=r['readable'],r['read_until']
            assert start<=f<stop
            assert np.all(clock[start:stop]==-1)
            clock[start:stop]=i
            poses[start:stop]=np.asarray([rectangles[r['line']][str(k)][:4] for k in range(start,stop)])
            info={k:r[k] for k in ('line','role','readable','read_until')}
            info['reference']=f
            xy,sign,high,n,plate=pair(c,a,info,poses[f])
            markers.append(xy)
            tones.append(sign)
            base=ordinates(plate)*(219./255.)+16.
            metrics=signal(base,poses[f],xy,sign,1.)
            info.update(marks=n,polarity=int(sign),peak=round(high,1),
                        median=round(float(metrics[0]),2),weak=round(float(metrics[1]),2))
            rows.append(info)
            print(f,r['line'],info['polarity'],n,info['median'],info['weak'],flush=True)
            assert metrics[0]>70 and metrics[2]>.94
        c.gpu()
    finally:
        c.release()
    data={name:np.asarray(value) for name,value in dict(clock=clock,poses=poses,
             markers=markers,tones=tones).items()}
    np.savez_compressed(BANK,**data)
    exportjson(PROPERTIES,dict(rows=rows,positions=int(np.sum(clock>=0)),
        reference='Isolated typical reading position with exact unlettered substrate',
        samples=SAMPLES_PER_LAYER,layout=tag))
    print('Letter probe clock',int(np.sum(clock>=0)),'positions')

class Readings:
    def __init__(self,stock):
        self.stock=stock
        self.enabled=stock.complete and BANK.is_file() and PROPERTIES.is_file()
        if not self.enabled:return
        report=readjson(PROPERTIES)
        self.rows=report['rows']
        with np.load(BANK) as data:
            self.clock=data['clock']
            self.poses=data['poses']
            self.marks=data['markers']
            self.tones=data['tones']
        self.values=np.full((FRAMES,4),np.nan,dtype='f4')
        assert len(self.rows)==len(self.marks)==len(self.tones)
    def add(self,f,frame):
        if not self.enabled:return
        idx=self.clock[f]
        if idx<0:return
        w,h=self.stock.w,self.stock.h
        plane=np.frombuffer(frame,dtype='u1',count=w*h).reshape(h,w)
        self.values[f]=signal(plane,self.poses[f],self.marks[idx],self.tones[idx],w/W)
    def finish(self):
        if not self.enabled:return {}
        assert np.isfinite(self.values[self.clock>=0]).all()
        output=[]
        for i,row in enumerate(self.rows):
            first,stop=row['readable'],row['read_until']
            values=self.values[first:stop]
            high,thin,covered,background=values.T
            weakest=int(np.argmin(high))+first
            # An isolated weak reading invites an optical review. The criterion
            # compares the exact design's ink and its own nearby background.
            q=np.minimum(.50*row['median'],64.)
            weak=np.flatnonzero((high<q)|(thin<18.)|(covered<.82))+first
            output.append(dict(role=row['role'],line=row['line'],first=first,last=stop-1,
                count=len(values),weakest=weakest,least_ink=round(float(high.min()),2),
                least_thin=round(float(thin.min()),2),least_coverage=round(float(covered.min()),4),
                starts=round(float(high[0]),2),ends=round(float(high[-1]),2),inspect=spans(weak)))
        name='test/'+self.stock.name+'-reading'
        np.savez_compressed(name+'.npz',values=self.values,clock=self.clock)
        report=dict(fields=['median ink difference','17th percentile ink difference',
                     'fraction over 20 display levels','substrate'],rows=output,
                    recorded=int(np.sum(self.clock>=0)),inspect=sum(len(x['inspect']) for x in output))
        exportjson(name+'.json',report)
        return report

if __name__=='__main__':prepare(*sys.argv[1:])
