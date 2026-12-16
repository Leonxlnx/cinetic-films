"""A rolling line of live type. Only the ink inside the sentence is mapped.

The travelling turn goes through pi radians, timed by lateral position in
the completed run. The two sides are shaped independently, so each outgoing
and incoming word is truly set, with its own spacing and counters. A spoken
syllable controls the small variation in the lift along the text.
"""
from words import *
import signal_type as speech,cut

@lru_cache(maxsize=8)
def contour(text,size,w,h,weight,track):
    s,c=layer(w,h*2)
    c.scale(1,2)
    v=run(text,size,weight,track)
    with posed(c,w*.5,h*.5):draw(c,v.path,WHITE)
    alpha=pixels(s.makeImageSnapshot())[:,:,3]
    # Integrate the vertical ink now. A nearly horizontal letter might
    # fit its entire height in a display pixel during the turn.
    prefix=np.zeros((h*2+1,w),'f')
    np.cumsum(alpha,axis=0,dtype='f',out=prefix[1:])
    return prefix

@lru_cache(maxsize=2)
def mapping(width,height):
    x=np.arange(width,dtype='f')[None,:]
    y=np.arange(height,dtype='f')[:,None]+.5-height*.5
    # The paper sound runs from right to left. The recorded "one" arrives
    # just before the rest of the new line, opposite the outgoing "You".
    progress=1-(x+.5)/width
    raw=speech.amplitudes(('one',),width)[None,:].astype('f')
    pressure=cv2.GaussianBlur(raw,(181,1),30,borderType=cv2.BORDER_REPLICATE)
    return np.broadcast_to(x,(height,width)).copy(),y,progress,pressure

def optical_face(t,a,b,w,h,col,peak,lag=.337):
    xs,y,phase,sound=mapping(w,h)
    local=np.clip((t-phase*lag)/(1-lag),0,1)
    angle=local*local*(3-2*local)*np.float32(np.pi)
    secant=np.abs(np.cos(angle))
    dy=np.sin(angle)
    # Gain follows the real consonant and vowel envelope but stays below
    # a quarter of the visible ink's height. No arbitrary jitter.
    center=-(.115+.082*sound)*h*dy
    inv=1/np.maximum(.0002,secant)
    inv_y=(y-center)*inv*2+h
    src=np.where(local<.5,a,b)
    hi=cv2.remap(src,xs,inv_y+inv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    lo=cv2.remap(src,xs,inv_y-inv,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    coverage=(hi-lo)*(.5*secant)
    highlight=np.maximum(0,dy)**1.18
    colors=np.array(rgb(col)[::-1],dtype='f')
    ac=np.array(rgb(peak)[::-1],dtype='f')
    shade=(colors[None,None,:]+highlight[:,:,None]*(ac-colors)[None,None,:])/255.
    out=np.empty((h,w,4),'f')
    out[:,:,:3]=coverage[:,:,None]*shade
    out[:,:,3]=coverage
    return out

def roll(c,f,first,last,left,right,size,*,x=CX,y=CY,weight=460,track=-.018,
         col=PLUM,peak=CORAL):
    va=run(left,size,weight,track)
    vb=run(right,size,weight,track)
    if f<=first or f>=last:
        with posed(c,x,y):
            draw(c,(va if f<=first else vb).path,col)
        return
    w=ceil((max(inkdim(va)[0],inkdim(vb)[0])+12)*.5)*2
    h=ceil(max(inkdim(va)[1],inkdim(vb)[1])*.82)*2
    a=contour(left,size,w,h,weight,track)
    b=contour(right,size,w,h,weight,track)
    # The moving line is the only item integrated. The field stays unfiltered.
    rapid=ease(f,first,first+9)*(1-ease(f,last-9,last))
    n=1+ceil(5*rapid*min(1.,abs(c.getTotalMatrix().getScaleX())))
    frame=0
    for i in range(n):
        pos=f+((i+.5)/n-.5)*.37
        frame=frame+optical_face(u(pos,first,last),a,b,w,h,col,peak)
    out=dataimg(np.rint(frame/n).clip(0,255).astype('uint8'),True)
    image(c,out,center(x,y,w,h))
