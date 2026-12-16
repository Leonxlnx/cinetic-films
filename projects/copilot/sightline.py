"""Conservative title clearance from the actual projected printed sheets."""
from device import *
from fit import gather
from collections import defaultdict

def segments(raw):
    p=raw[...,:2].astype('f8')/raw[...,3:4]*[960.,540.]+[960.,540.]
    pack=lambda a,b:np.concatenate((a.reshape(-1,2),b.reshape(-1,2)),axis=0)
    return pack(p[:,:,:-1],p[:,:,:,:-1]),pack(p[:,:,1:],p[:,:,:,1:])

def span(lines,axis,first,last):
    a,b=lines
    perp=1-axis
    # Include the exact intersections with the extremal glyph bearings.
    inside=(a[:,axis]>=first)&(a[:,axis]<=last)
    final=(b[:,axis]>=first)&(b[:,axis]<=last)
    pieces=[a[inside,perp],b[final,perp]]
    for v in (first,last):
        m=(a[:,axis]-v)*(b[:,axis]-v)<0.
        f=(v-a[m,axis])/(b[m,axis]-a[m,axis])
        pieces.append(a[m,perp]*(1.-f)+b[m,perp]*f)
    values=np.concatenate(pieces)
    return (values.min(),values.max()) if len(values) else None

class Gap:
    def __init__(self):
        self.lettering=gather().by_time
        self.series=defaultdict(list)
        self.complete=defaultdict(list)
    def sample(self,k,raw):
        if 137<=k<247:
            mode='intro'
            labels=('Change','one','thing.')
            lines=[segments(raw[:12]),segments(raw[12:])]
        elif 558<=k<713:
            mode='question'
            labels=('And the','other','half?')
            lines=segments(raw)
        else:return
        counts=0
        for label in labels:
            if label not in self.lettering[k]:continue
            state=self.lettering[k][label]
            x,y,r,b=state['box']
            if state['aperture']<.5:continue
            metrics={}
            if mode=='intro':
                top=span(lines[0],0,x,r)
                bottom=span(lines[1],0,x,r)
                if top:metrics['top']=float(y-top[1])
                if bottom:metrics['bottom']=float(bottom[0]-b)
            else:
                edge=span(lines,1,y,b)
                if edge:metrics['right']=float(edge[0]-r)
            valid=[g for g in metrics.values() if np.isfinite(g)]
            gap=min(valid) if valid else 1920.
            self.series[label].append(dict(frame=k,clearance=round(gap,3),aperture=round(float(state['aperture']),4)))
            if state['aperture']>=.90 and gap>=2.:counts+=1
        if counts==len(labels):self.complete[mode].append(k)
    def result(self):
        names={}
        for label,rows in self.series.items():
            ready=[a for a in rows if a['aperture']>=.9]
            if not ready:continue
            low=min(ready,key=lambda a:a['clearance'])
            names[label]=dict(**low,at390=round(390./1920.*low['clearance'],3))
        spans={}
        for mode,frames in self.complete.items():
            windows=[]
            for k in frames:
                if not windows or windows[-1][1]+1<k:windows.append([k,k])
                else:windows[-1][1]=k
            a,b=max(windows,key=lambda r:r[1]-r[0])
            spans[mode]=dict(start=a,stop=b+1,visible_sec=round((b+1-a)/60.,3))
        print('Type and paper',spans,names,flush=True)
        return dict(open_threshold=.9,visible=spans,closest=names,samples=self.series)
