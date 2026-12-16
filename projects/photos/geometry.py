"""Verify the composition at subframe shutter positions without changing assets."""
from optics import *
import cinema,select_day,edit,flight,dawn,itertools
from PIL import Image

def occlusion():
    maximum=0
    worst=None
    for j in range(1154*8,1177*8):
        f=j/8
        windows=[edit.register_window(f,i,181,552,1561,162) for i in range(10)]
        shut=quint(f,1159,1177)
        top=181-32*ease(f,1118,1161)+981*shut
        z=1.187+.164*ease(f,1093,1159)+.012*sin(pi*shut)
        left=960-443*z
        right=960+443*z
        r=94*z
        def visible(x,y):
            dx=max(left+r-x,x-right+r,0)
            dy=max(top+r-y,0)
            return dx**2+dy**2>r*r+1
        for (i,(x,y,w,h)),(n,(xx,yy,ww,hh)) in itertools.combinations(enumerate(windows),2):
            a=max(x-w/2,xx-ww/2)
            b=max(y-h/2,yy-hh/2)
            c=min(x+w/2,xx+ww/2)
            d=min(y+h/2,yy+hh/2)
            distance=min(c-a,d-b)
            if distance>maximum and (visible(a,b) or visible(c,b)):
                worst=(f,i,n,a,b,c,d)
                maximum=distance
    assert maximum<=1,(maximum,worst)
    return maximum

def exposures():
    pairs=[]
    for k,j,a,b in [(107,108,flight.EYE107,flight.EYE108),
            (109,112,flight.YELLOW109,flight.YELLOW112),
            (112,115,flight.STRIPE112,flight.STRIPE115),
            (115,117,flight.STRIPE115,flight.STRIPE117),
            (117,124,flight.STRIPE117,flight.LOW124),
            (124,125,flight.LOW124,flight.LOW125),
            (125,130,flight.HIGH125,flight.HIGH130)]:
        xa,ya=flight.FRAMES[k][1].point(*a)
        xb,yb=flight.FRAMES[j][0].point(*b)
        err=math.hypot(xb-xa,yb-ya)
        assert err<.01 and 0<xa<1920 and 0<ya<1080
        pairs.append({'frame':edit.FENCES[edit.ORDER.index(j)],'before':k,'after':j,
                      'x':round(xa,3),'y':round(ya,3),'model_error_px':round(err,6)})
    coverage=[]
    for k in flight.FRAMES:
        with Image.open(ROOT/'assets'/f'{k:03}.jpg') as im:
            z=im.width/330.
            low=im.height/z
        minimum=10**8
        nearest=10**8
        for j in range(601):
            frame=flight.frame_for(k,j/600)
            width=frame.width*z
            minpx=min(frame.left,frame.top,330-frame.width-frame.left,low-frame.height-frame.top)*z
            assert minpx>-.01 and width>=1920,(k,j,minpx,width)
            minimum=min(minimum,width)
            nearest=min(nearest,minpx)
        coverage.append({'id':k,'minimum_source_width_px':round(minimum,2),'closest_edge_px':round(nearest,3)})
    return pairs,coverage

def check():
    guard.budget(ROOT)
    data={'largest_visible_overlap_px':occlusion()}
    data['registrations'],data['coverage']=exposures()
    data['largest_depth_underlap_px']=round(float(dawn.validate()),5)
    assert data['largest_depth_underlap_px']<=.01
    print(data)
    return data

if __name__=='__main__':check()

