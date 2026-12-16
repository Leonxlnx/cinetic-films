"""A moving repeat in woven coordinates.

Each visible thread keeps its own location, depth and illumination. A distance
field delays the spacing law as it travels along the fabric. The two middle
bands are in register with the numeric inspector. The next pair take a
little longer to arrive. Resolve visible strand ownership with four samples.
"""
from paint import *
from material import plate,bgr,inspector
from pinning import spacing

class Interval:
    count=128
    start=434.
    finish=493.
    def __init__(self):
        check()
        self.coral=plate('knit-cor.png')
        self.pale=plate('knit-ivory.png')
        ids=plate('knit-rows.png')
        assert ids.shape==(2*H,2*W)
        yarn=np.abs(np.arange(256,dtype='int16')-127).astype('uint16')
        index=cv2.LUT(ids,yarn)
        self.rows=float(index.max())
        a=index[::2,::2];b=index[1::2,::2]
        c=index[::2,1::2];d=index[1::2,1::2]
        self.where=np.flatnonzero((a!=d)|(b!=d)|(c!=d))
        self.rows_n=int(index.max())+1
        self.row=np.arange(self.rows_n,dtype='float32')[:,None]
        assert self.rows_n<240
        self.delays=np.arange(self.count,dtype='float64')*.25
        self.clock=np.linspace(434,449,601)
        self.pitches=np.array([spacing(t)*.25 for t in self.clock])
        # Each wave begins on the measurement line. Overhang and depth
        # of crossing plies make the side farther from that line irregular.
        v=np.abs(np.arange(H,dtype='float32')[:,None]+.5-H/2)
        x=np.arange(W,dtype='float32')[None,:]+.5-W/2
        k=d.astype('float32')
        bow=.039*np.abs(x)+17*np.sin(k*1.735)+6.8*np.cos(k*.71+x*.049)
        drift=.86*(x<0)+.46*np.cos(k+x*.026)
        offset=bow*np.minimum(1,v/128)
        arc=np.maximum(0,(v+offset)/540)
        times=19.8*np.power(arc,.86)+drift*np.minimum(1,v/163)
        delay=np.clip(4*times+.5,0,self.count-1).astype('uint16')
        self.code=(d*self.count+delay).ravel()
        yy=delay.ravel()[self.where]
        self.rails=np.stack([q.ravel()[self.where]*self.count+yy for q in (a,b,c,d)],axis=0)
        self.pre=self.image(self.start)
        self.post=self.image(self.finish)
    def table(self,t):
        out=np.zeros((self.rows_n,self.count),dtype='float64')
        for n in range(3):
            # For a width of a whole number of yarns, the fractional part
            # of either edge rides over precisely one row. The same center
            # law visits both old and new course positions without a cut.
            p=self.start+(t-self.start-5.73*n-self.delays)*(15/(15+3.86*n))
            pitch=np.interp(p,self.clock,self.pitches)[None,:]
            distance=np.abs(self.row-pitch*(n+.5))
            weight=np.clip(2-distance,0,1)
            np.maximum(out,weight,out=out)
        return np.rint(255*out).astype('uint8').ravel()
    def weight(self,t):
        palette=self.table(t)
        w=palette[self.code]
        blend=(palette[self.rails].sum(axis=0,dtype='uint16')+2)>>2
        w[self.where]=blend
        return w.reshape(H,W)
    def image(self,t):
        amount=self.weight(t).astype('float32')*(1/255)
        return bgr(cv2.blendLinear(self.coral,self.pale,1-amount,amount))
    def show(self,c,t):
        if t<=self.start:img=self.pre
        elif t>=self.finish:img=self.post
        else:img=self.image(t)
        c.drawImage(img,0,0,SAMPLE)

@memo(1)
def interval():return Interval()

def reveal(c,t):
    interval().show(c,t)
    inspector(c,t)

def trial():
    from material import close,knit
    import time
    st=time.perf_counter()
    a=interval()
    print('interval',a.rows_n,'rows,',len(a.where),'edge pixels,',time.perf_counter()-st,'s',flush=True)
    s,c=dest(1539,872,0x15161e)
    for i,t in enumerate((441,455)):
        for j,draw in enumerate((close,reveal)):
            with move(c,2+i*768,2+j*434,.398),cropped(c,0,0,W,H):
                draw(c,t)
    write_snapshot(s,D/'proof/weave-compare.png')
    base=knit()
    print('endpoint errors',flush=True)
    for im,prior in [(a.pre,base.a),(a.post,base.b)]:
        rd=cv2.cvtColor(im.toarray(),cv2.COLOR_BGRA2BGR)
        delta=cv2.absdiff(rd,prior)
        print(float(delta.mean()),int(delta.max()),flush=True)
    # Verify the named spacing against the central dye row without
    # generating a sequence of images.
    for t in (433,434,438,440.5,443,446,449,462):
        table=a.table(t).reshape(-1,128)[:,0].astype('float64')
        central=np.arange(14)
        expected=spacing(t)
        got=8*np.average(central,weights=table[:14])
        print(t,'inspector',round(expected,3),'yarn estimate',round(got,3))
        assert abs(got-expected)<.025
    print('total',time.perf_counter()-st,flush=True)
    interval.cache_clear()
    knit.cache_clear()
if __name__=='__main__':trial()
