"""Visual clearance of the releasing surface at the tips of both stems.

Everything is measured in the plane through the centre of the composition.
A bright edge that grows out of the end of a stem suggests a physical cable.
Find sustained tangencies, then use a native playback for the decision.
"""
from scorestage import *
from cut import point

def distance(b,levels,x,y,times):
    x=np.array(x);y=np.array(y)
    i=b*60./117.*60
    low,mid,high=mix(levels[int(i)],levels[int(i)+1],i-int(i))
    h=zoom(5.18,4.82,s(b,56.09,59.56))*zoom(1.,5.72/4.82,ease(b,61.1,66.11))
    release=ease(b,58.31,63.31)
    t=.14+(b-59.59)*.287+times*(1.-release)
    # Radial movement at the release is included even before the split has
    # become visible. Sample across the projected width of the sheet.
    lane=np.linspace(-1.,1.,13)[None,:]
    split=s(b,53.79,56.83)
    x=x*(1.+4.14/16.)
    tilt=.74*(.91*np.sin(.69*x+1.93*t-.16)+.31*np.cos(1.11*x-1.26*t))*(.21+.79*split)+.16*lane
    width=1.12*lane*(1.+.12*np.sin(.92*x-2.02*t))
    rise=low*np.sin(x*.83+t*2.09)+mid*np.sin(x*1.34-t*1.57)+high*np.sin(x*2.82+t)
    lift=(rise-.19*x)*(.03+.97*split)-3.27*(1.-split)
    view_y=(lift+.72*width*np.sin(tilt))*(16./(20.14-.72*np.cos(x*.61+t*.94+.38)-.72*width*np.cos(tilt)))
    return np.min(np.abs(view_y-y),axis=1)*1080./h

def estimate():
    grid=np.load(HERE/'bands.npy')
    phase=np.linspace(-.97,1.04,68)[:,None]
    times=np.arange(57.7,61.03,.05)
    edges=[]
    for b in times:
        phi=[]
        for i,m in enumerate(duet(b).values()):
            bands=grid[:,:,i]
            levels=np.column_stack((.87+.17*bands[:,:13].mean(1),.34+.24*bands[:,13:33].mean(1),.061+.103*bands[:,33:].mean(1)))
            p=point(m,((2*i-1)*1.867,1.064,-.107))
            x,y,_=p*16./(16.-p[2])
            phi.append(distance(b,levels,x,y,phase))
        edges.append(phi)
    raw=np.array(edges)
    hold=(times>59.)&(times<60.61)
    frame=(times>59.48)&(times<59.77)
    scores=.64*np.minimum(raw[hold],180).mean(axis=(0,1))+.36*np.minimum(raw,240).mean(axis=(0,1))
    count=0
    for j in np.argsort(scores)[::-1]:
        count+=1
        if count>7:break
        print(round(phase[j,0],3),round(scores[j],2),'mean',raw[frame,:,j].mean(0).round(1),'min',raw[hold,:,j].min(0).round(1),'inside',(raw[hold,:,j]<64.).sum(0))
    for k in (0.,.4,-.49,-.25,.25,.7):
        j=np.argmin(abs(phase[:,0]-k))
        print(round(phase[j,0],3),round(scores[j],2),'mean',raw[frame,:,j].mean(0).round(1),'min',raw[hold,:,j].min(0).round(1))
if __name__=='__main__':estimate()
