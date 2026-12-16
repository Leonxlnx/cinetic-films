"""Independent measurements from the live vertex output at 1920 x 1080."""
from device import *
from collections import defaultdict

def gaps(a,b):
    # Clip-space perspective divide, then convert to the native frame.
    def plane(z):return z[...,:2]/z[...,3:4]*[960.,540.]
    return np.linalg.norm(plane(a.astype('f8'))-plane(b.astype('f8')),axis=-1)

def extreme(a,b,k):
    delta=gaps(a,b)
    idx=np.unravel_index(np.argmax(delta),delta.shape)
    d=np.linalg.norm(a[...,4:7]-b[...,4:7],axis=-1)
    return dict(frame=k,px=round(float(delta.max()),7),
                spatial=round(float(d.max()),7),at=[int(i) for i in idx])
def row_crossings(row,coarse=False):
    # At the midpoint of each physical strip, how much clear space is there
    # to the next? Read from the actual shape after the perspective divide.
    ends=row[(1 if coarse else 0):-1:(2 if coarse else 1),1,2,9]
    starts=row[(2 if coarse else 1)::(2 if coarse else 1),0,0,9]
    px=gaps(ends,starts)
    return dict(count=len(px)+1,native_separations=px.round(4).tolist(),
                smallest_at_390=round(float(px.min())*390./1920.,4))

def row_clearance(raw):
    # The upper and lower boundaries need to stay inside the frame through
    # the complete rotation. This probe uses 19 points along each of six
    # rulings. The image-space audit takes every decoded frame in the move.
    pos=raw[...,:2]/raw[...,3:4]*[960.,540.]+[960.,540.]
    return np.array([pos[...,0].min(),pos[...,1].min(),
                     1920.-pos[...,0].max(),1080.-pos[...,1].max()])

class Inspector:
    def __init__(self):
        from sightline import Gap
        self.type=Gap()
        self.table=defaultdict(list)
        self.counts=[]
        self.clearance=[]
    def record(self,k,name,x,y):
        self.table[name].append(extreme(x,y,k))
    def sample(self,k,raw):
        self.type.sample(k,raw)
        upper,lower=raw[:12],raw[12:]
        if k not in range(688,768):self.record(k,'folded_return',raw[:,0,2],raw[:,1,0])
        if k<=480:self.record(k,'six_upper',upper[0::2,1,2],upper[1::2,0,0])
        if k<688 or 1584<=k<1629:
            self.record(k,'six_lower',lower[0::2,1,2],lower[1::2,0,0])
        if 110<=k<129 or 1730<=k<=1780 or 1974<=k<2186:
            self.record(k,'front_binding',upper[...,0,:],lower[...,0,:])
        if 2358<=k:
            self.record(k,'reverse_binding',upper[...,0,:],lower[...,0,:])
            self.record(k,'reverse_tops',upper[:-1,0,0],upper[1:,1,2])
            self.record(k,'reverse_bases',lower[:-1,0,0],lower[1:,1,2])
        if k in (112,124,543,624,1718,1779,1880,1898,2047):
            self.counts.append(dict(frame=k,upper=row_crossings(upper,k<480),
                                    lower=row_crossings(lower,k<1629)))
        if 1834<=k<=1944 or 2047<=k<=2186:
            self.clearance.append(dict(frame=k,ltrb=row_clearance(raw).round(3).tolist()))
    def finish(self,folder):
        high={label:max(rows,key=lambda a:a['px']) for label,rows in self.table.items()}
        for name,row in high.items():print(name,row,flush=True)
        margin=[]
        for i,edge in enumerate(('left','top','right','bottom')):
            at=min(self.clearance,key=lambda r:r['ltrb'][i])
            margin.append(dict(edge=edge,frame=at['frame'],margin=at['ltrb'][i]))
        print('Turn',margin,flush=True)
        result=dict(separation_unit='native pixels',order=['left','top','right','bottom'],
                    maximum=high,smallest_margins=margin,counts=self.counts,
                    samples={name:len(rows) for name,rows in self.table.items()})
        (folder/'registration.json').write_text(json.dumps(result,indent=2),'utf8')
        (folder/'type.json').write_text(json.dumps(self.type.result(),indent=2),'utf8')
        (folder/'edges.json').write_text(json.dumps(dict(gaps=self.table,margins=self.clearance)),'utf8')
        return result
