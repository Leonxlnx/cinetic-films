"""Measure the local UV where the touch contact meets the scene graph."""
from gate import *
import scipy.ndimage as nd
def probe():
    cs=Camera(FORMATS['preview'])
    stamp=source('facet.glsl').replace('outPixel=vec4(max(vec3(.0),color),1.);','outPixel=vec4(3.+j,v,u,where.z);')
    cs.compile('face',stamp,source('facet.vert'),cs.geo,cs.idx)
    w,h=cs.render_size
    results=[]
    for f,k,target in ((1928,0.,(.369,.196)),(2201,1.,(.344,.218))):
        room()
        cs.now=f/60.
        page=position_touch(f)
        cx,cy,window,z,r,top,wide=page
        cs.clear()
        hit=T2 if k>.5 else T1
        signet(cs,f,page,(k,k,hit,.0,.0),2)
        buf=cs.image.read(components=4,alignment=1,dtype='f2')
        I=np.frombuffer(buf,'f2').reshape((h,w,4))
        xpix=round((cx+r*target[0])*w/1920)
        ypix=round((cy+r*target[1])*h/1080)
        label=np.rint(I[:,:,0].astype('f4')-3).astype('i2')
        mask=label==1
        sel=label[ypix,xpix]
        original=I[ypix,xpix].astype('f4')
        num=int(mask.sum())
        y,x=np.where(mask)
        profile=np.zeros((y.max()-y.min()+3,x.max()-x.min()+3),'f4')
        dy,dx=y-y.min()+1,x-x.min()+1
        profile[dy,dx]=1.
        inside=nd.distance_transform_edt(profile)[dy,dx]*1920/w
        u=I[y,x,2].astype('f4');v=I[y,x,1].astype('f4')
        ground=np.argmin((u-.56)**2+(v-.08)**2)
        seat=np.argmax(inside)
        locations=[]
        for i in [ground,seat]:
            xx,yy=(x[i]*1920/w-cx)/r,(y[i]*1080/h-cy)/r
            position=[round(float(t),4)for t in (xx,yy,u[i],v[i],inside[i])]
            locations.append(position)
        results.append(dict(frame=f,instance=int(sel),original=[round(float(i),3) for i in original],uv=locations[0],seat=locations[1]))
    print(results,flush=True)
    save(SEE/'hits.json',results)
    cs.finish()
if __name__=='__main__':probe()
