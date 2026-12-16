"""Measure how much of the crank is hidden by the downstroke."""
from shoe import *
from lightstudy import *
def ankle_track():
    v,f=equipment()
    a=v[:,7]
    shoe=v[(a==4.)&(v[:,6]>=21),:3].astype('float64')
    k=shoe[::7]
    sock=v[(a==5.),:3].astype('float64')[::4]
    return k,sock
def occupancy(k,c,track,scale=.1,focus=False):
    a=clock_time(k)[0]
    b=a/BEAT
    camera=fcam(k)
    axes=camera.params()
    frame=np.zeros((round(1080*scale),round(1920*scale)),'uint8')
    v=np.array([axes['rightAxis'],axes['upAxis'],axes['forward']])
    def proj(q):
        ray=(q-camera.eye)@v.T
        ray=ray[ray[:,2]>6.]
        pix=ray[:,:2]*(540.*axes['lens']/ray[:,2:])*[1.,-1.]+[960.,540.]
        return np.rint(pix*scale).astype('int32')
    angle=headroom(b)[1]+c/36.
    pivot=rider(angle)
    for m,((p,M),pts) in enumerate(zip(pivot,track)):
        q=pts.copy()
        q[:,:2]=q[:,:2]@M.T+p
        pix=proj(q)
        if len(pix)<3:continue
        hull=cv.convexHull(pix)
        cv.fillConvexPoly(frame,hull,1+m)
    if focus:return frame
    return (np.mean(frame>0.),np.mean(frame==2),np.mean(frame[round(230*scale):round(850*scale),round(660*scale):round(1320*scale)]>0.))
def test():
    track=ankle_track()
    keys=range(286,327,2)
    for c in range(-18,18):
        x=np.stack([occupancy(k,c,track) for k in keys])
        if c==0 or x[:,0].max()<.56:
            print(f'{c:3} {x[:,0].min():.2f} {x[:,0].max():.2f} leg {x[:,1].max():.2f} center {x[:,2].max():.2f}', ''.join(' .:-=+*#%@'[int(min(9,i*10))] for i in x[:,0]))
if __name__=='__main__':test()

