"""Numerical inspection of the last loaded stroke, with no picture output."""
from clearance import *
@memo(3)
def coverage(i):
    name=('straw','oxide','lapis')[i]
    q=cv.imread('assets/'+name+'.png',cv.IMREAD_UNCHANGED)
    return np.ascontiguousarray(q[...,3]).astype('f4')/255.
def at(f,p,points):
    # The wet ruled strips are linear across each section. Invert the
    # sheared transverse coordinate to locate the texture under a given
    # letter or pointer. For steep sections this is a geometric estimate.
    a,b=points.T
    result=np.zeros(len(a))
    for j in range(3):
        data=list(spread_line(f,p,j))
        if not data:continue
        s,u,x,y,w,slope=np.array(data).T
        assert np.all(x[1:]>x[:-1])
        xx=a
        for i in range(4):
            center=np.interp(xx,x,y)
            tilt=np.interp(xx,x,slope)
            xx=a+(b-center)*tilt
        row=np.interp(xx,x,w)
        du=(xx>=x[0])&(xx<=x[-1])
        v=.5+(b-center)/row
        valid=du&(v>=0.)&(v<=1.)
        if not np.any(valid):continue
        im=coverage(j)
        local=np.interp(xx,x,s)
        traveling=np.interp(xx,x,u)
        t=.19*local+.81*traveling
        if j==1:t=1.-t
        xs=(t*(im.shape[1]-1)).astype('f4')
        ys=(v*(im.shape[0]-1)).astype('f4')
        measure=cv.remap(im,xs,ys,cv.INTER_LINEAR).reshape(-1)*valid
        result+=measure*(1.-result)
    return result
def pointer(f):
    p=pull_coat(f)
    q=poly(p)
    alpha=at(f,p,q)
    return [float(f),round(p.x,1),round(p.y,1),round(float(alpha.max()),3),int((alpha>.5).sum())]
def margins(f):
    p=pull_coat(f)
    title=np.concatenate([wordmat(WRITE,FIN_SIZE,i) for i in range(len(WRITE.words))])
    grid,extent=brand()
    scale=LOCK/(extent[2]-extent[0])
    x=960-(extent[0]+extent[2])*scale*.5
    y=540-(extent[1]+extent[3])*scale*.5
    path=focus.around(grid,scale*2.)
    shape=(x,y)+scale*np.asarray([pt for loop in path for pt in loop])
    def above(points):
        alpha=at(f,p,points)
        under=points[alpha<.986]
        return dict(n=len(alpha),minimum=round(float(alpha.min()),3),over98=len(alpha)-len(under),
                 reserve=None if len(under)==0 else [round(float(under[:,0].min()),1),round(float(under[:,0].max()),1)])
    return dict(frame=f,words=above(title),logo=above(shape))
def verify():
    contact=[pointer(f) for f in range(2418,2544,2)]
    important=[margins(f) for f in [2515,2516,2517,2518,2520,2525,2527,2529,2531,2533,2535,2537,2539.5,2540.9,2541,2542]]
    save('proofs/signature.json',dict(contact=contact,cover=important))
    print('Tip off',[(x[0],x[-2]) for x in contact if x[3]<.72])
    print('Remaining text',[(z['frame'],z['words']['reserve']) for z in important])
    print('Coverage before intentional clipping',[(z['frame'],z['logo']['minimum']) for z in important])
if __name__=='__main__':verify()
