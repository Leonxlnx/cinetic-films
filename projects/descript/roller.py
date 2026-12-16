"""Two opposed runs of text winding through the common word 'count'."""
from words import *
RADIUS=71.5
ADVANCE=139.
BAND=94
ATLAS=72

@lru_cache(maxsize=12)
def masks(text,size,weight):
    sample=run(text,size,weight)
    w=ceil(inkdim(sample)[0])+12
    s,c=layer(w*2,4*ATLAS)
    c.translate(w,ATLAS*2)
    c.scale(2,2)
    draw(c,sample.path,WHITE)
    alpha=pixels(s.makeImageSnapshot())[:,:,3].copy()
    # Pixel centers, in real output units. A double-size source keeps
    # compressed strokes continuous through the upper and lower lips.
    x=np.arange(w,dtype='f')[None,:]+.5-w*.5
    y=np.arange(BAND*2,dtype='f')[:,None]+.5-BAND
    return alpha,x,y

def project(v,pos,degree,turn,side,col,size,weight=445):
    src,x,y=masks(v.text,size,weight)
    cx,cy=v.anchor()
    h,w=src.shape[0]//2,src.shape[1]//2
    sign=-1. if turn else 1.
    lift=(side-degree)*ADVANCE*sign
    if abs(lift)>BAND+46:return None
    bend=max(.001,sin(pi*degree))
    radius=RADIUS/bend
    theta0=y/radius
    section=np.arcsin(np.clip(theta0,-1.,1.))
    unroll=radius*section-lift-cy
    ca=np.sqrt(np.maximum(0.,1-theta0*theta0))
    depth=radius*(1-ca)
    pivot=sign*inkdim(v)[0]*.5
    remap_x=(x-pivot)*(1+depth/1810)+pivot
    ix=(remap_x*2+w-.5).astype('f')
    iy=np.broadcast_to((unroll+ATLAS)*2-.5,ix.shape).copy().astype('f')
    alpha=cv2.remap(src,ix,iy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    turn=degree if side else 1-degree
    # Keep counters on the visible face of the turn. A new line should
    # not first appear as an isolated dot at the opposite edge.
    light=(ca**1.15)*np.clip((BAND-np.abs(y))*.09,0.,1.)*ease(turn,.145,.43)
    alpha=np.round(alpha*light).clip(0,255).astype('uint8')
    data=np.empty((*alpha.shape,4),'uint8')
    data[:,:,3]=alpha
    for ch,k in enumerate(rgb(col)[::-1]):
        data[:,:,ch]=np.rint(alpha*(k/255.)).astype('uint8')
    return dataimg(data,True),center(pos[0]+cx,pos[1],w,BAND*2)

def run_pair(c,old,new,previous,current,phase,col,contrast,reverse=False,
             *,vx=0.,speed=0.,size=119):
    """The letters are mapped to a curved surface about a shared baseline."""
    if phase<=.001 or phase>=.999:
        item,xy,tone=(old,previous,col) if phase<=.001 else (new,current,contrast)
        move(c,item,*xy,tone,vx=vx,shutter=.265)
        return
    s=max(hypot(vx,speed*ADVANCE),1.)
    q=max(.25,min(1,abs(c.getTotalMatrix().getScaleX())))
    n=min(5,max(1,ceil(s*.29*q/.97)))
    left=min(previous[0]+old.ink[0],current[0]+new.ink[0])-9
    right=max(previous[0]+old.ink[2],current[0]+new.ink[2])+9
    rect0=bounds(left,CY-BAND-4,right,CY+BAND+4)
    with exposure_surface(c,rect0) as d:
        if d is None:return
        for i in range(n):
            t=((i+.5)/n-.5)*.29
            p=bound(phase+t*speed)
            for j,(ink,xy,hue) in enumerate(((old,previous,col),(new,current,contrast))):
                result=project(ink,(xy[0]+vx*t,xy[1]),p,reverse,j,hue,size)
                if result is None:continue
                img,r=result
                exposure_sample(d,img,r,1/n)

def compare():
    import demo
    s,d=layer(1390,1230,BLACK)
    frames=[946,955,960,964,968,972,977,982,991]
    w,h=677,124
    for i,f in enumerate(frames):
        for j in (0,1):
            t,c=layer(w,h,PLUM)
            c.translate(w/2,h/2)
            c.scale(.45,.45)
            c.translate(-CX,-CY)
            demo.retitle(c,f,curved=bool(j))
            x=12+j*689
            y=i*(h+11)+11
            d.drawImage(t.makeImageSnapshot(),x,y)
            label(d,str(f),x+12,y+h-15,16,CREAM,440)
    jpg(PROOF/'opposed-2.jpg',s.makeImageSnapshot(),99)

if __name__=='__main__':compare()
