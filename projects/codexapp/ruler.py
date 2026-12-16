"""Projection ruler for a foreground lobe. Sparse pose studies only."""
from touch import *
def verify(scene,f):
    scene.now=f/60
    portrait(scene,f,2)
    w,h=scene.render_size
    raw=scene.image.read(components=4,alignment=1,dtype='f2')
    image=np.frombuffer(raw,'f2').reshape(h,w,4).astype('f4')
    label=np.round(image[:,:,0]-3.).astype('i4')
    g=label>=0
    tally=np.bincount(label[g],minlength=6)
    foreground=int(np.argmax(tally))
    v=image[:,:,1]
    u=image[:,:,2]
    z=image[:,:,3]
    b=label==foreground
    ids=np.where(b)
    if not b.any():return []
    def mid(x0):
        i=int(w*x0/1920)
        id0=np.where(b[:,i])[0]
        if len(id0)==0:return None
        a,c=min(id0),max(id0)
        return tuple(round(x*1080/h) for x in (a,c))
    near=np.argmin(((u-.535)**2+(v-.03)**2)*b+np.logical_not(b)*99.)
    ry,rx=divmod(near,w)
    loc=tuple(round(float(q),3)for q in (u[ry,rx],v[ry,rx],z[ry,rx]))
    med=round(np.median(z[b]).item(),3)
    return [int(f),foreground,round(tally[foreground]*100/w/h),[round(rx*1920/w),round(ry*1080/h),*loc],med,[mid(x)for x in (480,720,960,1200,1440)]]
def survey():
    sc=Test(448,1.)
    import transport
    orig=transport.source
    def debug(k):
        source=orig(k)
        if k=='facet.glsl':
            return source.replace('    color=exposure(color);','    color=exposure(color);').replace('outPixel=vec4(max(vec3(.0),color),1.);','outPixel=vec4(3.+j,v,u,where.z);')
        return source
    transport.source=debug
    table=[]
    for f in (2014,2028,2041,2046,2051,2056,2061,2066,2070,2074,2079,2084,2089,2094,2099,2104,2109,2114,2119,2126,2135):
        room()
        table.append(verify(sc,float(f)))
    save(SEE/'ruler.json',table)
    for row in table:print(row)
if __name__=='__main__':survey()
