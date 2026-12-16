"""A sampled message becomes two native marks. Construct an order-preserving split
of the source area, using a local vertical band for each column of the target mark.
Unused cells outside the original rounded corners are excluded. No random spraying.
"""
from studio import *
from graphics import profile_draw
from desktop import sample
def field(k,n,nc):
    sf=sk.Surface(864,864);c=sf.getCanvas();c.clear(0)
    profile_draw(c,k,432,432,810,0xffffff,0x000000)
    im=pix(sf.makeImageSnapshot())
    # Store only cells covered by the silhouette. Apertures remain white.
    best=[]
    for u in np.arange(nc*.61,nc*1.05,.022):
        axis=np.arange(-u/2.,u/2.+.001)
        ix=np.clip((432.+810.*axis/u).astype(int),0,863)
        dots=im[np.ix_(ix,ix)][:,:,0]>.0
        y,x=np.nonzero(dots)
        best.append((abs(len(y)-n),len(y),u,x,y))
    cost,size,u,x,y=min(best,key=lambda q:q[0])
    order=np.lexsort((y,x))
    a=np.stack([x,y],1)[order]/u-.5
    i=((np.arange(n)+.5)*len(a)/n).astype(int)
    print(k,n,len(a),u)
    return a[i]
def marks(nc=60,nr=24,file='relay.flt'):
    rx=89.*5.28;ry=18.*5.28
    xc=(np.arange(nc)+.5)*rx/nc
    yc=(np.arange(nr)+.5)*2*ry/nr-ry
    xy=np.stack(np.meshgrid(xc,yc,indexing='ij'),axis=2).reshape((-1,2))
    test=np.maximum(0,np.abs(xy)-np.array([rx,ry])+16.*5.28)
    orig=xy[(np.linalg.norm(test,axis=-1)-16.*5.28)<1.]
    ab=[]
    for side,key in ((-1,'22'),(1,'24')):
        x=orig.copy();x[:,0]*=side
        v=field(key,len(x),nc)
        if side==-1:v=v[::-1].copy()
        idx=np.empty_like(x)
        # Match local bands. Preserve vertical order even when the height of a column varies.
        for j in range(0,len(x),nr):
            part=v[j:j+nr]
            idx[j:j+nr]=part[np.argsort(part[:,1],kind='stable')]
        ab.append(np.column_stack((x,idx)))
    out=np.stack(ab)
    with (A/file).open('wb') as h:
        h.write(struct.pack('<III',out.shape[1],out.shape[0],4));h.write(out.astype('<f4').tobytes())
    print('cells',2*len(orig),out.shape)
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:marks(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]+'.flt')
    else:marks()
