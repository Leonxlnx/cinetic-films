"""Plot projected motion, contacts and optical clearances without drawing any pictures."""
from firstlight import *
from contours import uniforms

TABLE=frequency_table()

def sample(u,v):
    # Reconstruct the sampler used by the section program, including the repeat seam.
    h,w,_=TABLE.shape
    x=u*w-.5
    y=np.clip(v*h-.5,0.,h-1.)
    i=np.int32(np.floor(x));j=np.int32(y)
    q=np.minimum(h-1,j+1)
    tx=(x-i)[...,None]
    ty=(y-j)[...,None]
    upper=TABLE[j,i%w]*(1.-tx)+TABLE[j,(i+1)%w]*tx
    lower=TABLE[q,i%w]*(1.-tx)+TABLE[q,(i+1)%w]*tx
    return upper*(1.-ty)+lower*ty
def section(opts):
    s=uniforms(opts).astype('f8')
    origin,right,down,depth=(v[:3] for v in s[:4])
    width,height,loft,lift=s[4]
    offset,reach,level,spread=s[5]
    count,n,drift,variance=s[6]
    flip,fan,lead,recession=s[7]
    tip,fade,opening,wall=s[8]
    d=np.linspace(1.,.0,int(count))[None,:,None]
    col=np.linspace(.0,1.,int(n)+1)[None,None,:]
    side=np.array((-1.,1.))[:,None,None]
    x=side*(tip+width*(1.+wall)*col+fan*(.15*d+.85*d**1.35))
    audio=sample(offset+side*reach*col+d*drift+(side<0)*lead,np.clip(level+d*spread,.0,1.))
    if s[0,3]>.0001:
        alternate=sample(offset+side*reach*(1.-col)+d*drift,np.clip(level+d*spread,.0,1.))
        audio[0]=lerp(audio[0],alternate[0],s[0,3])
    h=audio[:,:,:,:2]
    h=lerp(h,np.clip(.28*audio[:,:,:,2:3]+h*(.54+.62*audio[:,:,:,3:4]),0.,1.),d[...,None]*variance)
    h=lerp(h,h[:,:,:,::-1],flip)
    taper=1. if fade<.1 else smooth(np.clip(col*width/(fade+.001),.0,1.))
    h=np.maximum(h,.004)*height*((1.+recession*d)*taper)[...,None]
    outer=opening+height+1400.
    inner=opening+height-np.where(side<0,h[...,0],h[...,1])
    top=lerp(-h[...,0],np.where(side<0,-outer,inner),wall)+lift*d
    bottom=lerp(h[...,1],np.where(side<0,-inner,outer),wall)+lift*d
    ua=origin+right*x[...,None]+depth*(d*loft)[...,None]
    pt=ua[None,:,:,:,:]+down*np.stack((top,bottom))[...,None]
    if np.min(pt[...,2])<0.:
        # Keep projected samples behind the lens out of the inspection region.
        pt[pt[...,2]<.002]=np.array((5000.,5000.,1.))
    xy=pt[...,:2]/pt[...,2:]
    return xy

def bounds(a,t):
    if t<73.:
        size=86.
        m=a.text(LABEL,'sans',490,-.042)
        w,h=m.metrics(size)[:2]
        icon=size*1.064
        width=w+icon+size*.276
        y=530.+6.*(1.-fall(-7.,33.,t,4.4))
        return (X-width/2,y-icon/2,X+width/2,y+icon/2)
    if t<83. or t>169.:return
    m=a.text(HEADING,'sans',470,-.039)
    w,h=m.metrics(79.)[:2]
    x=X+18.*(1.-fall(81.,102.,t))
    y=532.-.5*ramp(144.,197.,t)
    return (x-w/2,y-h/2,x+w/2,y+h/2)
def clearances(points,box,mode='first'):
    x0,y0,x1,y1=box
    xs,ys=points[...,0],points[...,1]
    result=[]
    if mode=='first':
        for branch in range(2):
            lo=ys[0,branch]
            hi=ys[1,branch]
            eligible=(lo<y1)&(hi>y0)
            sides=xs[:,branch][:,eligible]
            gap=x0-np.max(sides) if branch==0 else np.min(sides)-x1
            result.append(gap)
    else:
        for branch in range(2):
            inner=1-branch
            xx=xs[inner,branch]
            yy=ys[inner,branch][(xx>=x0-6)&(xx<=x1+6)]
            gap=y0-np.max(yy) if branch==0 else np.min(yy)-y1
            result.append(gap)
    return [round(float(q),2) for q in result]
def measure(t,seq,current,before,after,atlas=None):
    vx,vy=np.moveaxis((after-before)*.5,-1,0)
    x,y=current[...,0],current[...,1]
    dx,dy=np.gradient(x,axis=3),np.gradient(y,axis=3)
    v=np.hypot(vx,vy)
    normal=abs(vx*dy-vy*dx)/np.maximum(.002,np.hypot(dx,dy))
    hit=(x>=0)&(x<=1920)&(y>=0)&(y<=1080)
    def values(q):
        if not hit.any():return [0.]*4
        return [round(float(a),2) for a in np.percentile(q[hit],[50,85,97,100])]
    metrics=dict(frame=t,visible=int(hit.sum()),speed=values(v),cross=values(normal))
    box=bounds(atlas,t) if atlas is not None else None
    if box:
        metrics['margin']=clearances(current,box,'first' if t<73 else 'second')
    if t<76:metrics['tip']=round(contact(t),2)
    return metrics
def scan(seq,first,end,atlas=None):
    prior,current=section(seq(first-1)),section(seq(first))
    data=[]
    for t in range(first,end):
        after=section(seq(t+1))
        data.append(measure(t,seq,current,prior,after,atlas))
        prior,current=current,after
        if t%100==99:guard.budget(ROOT,10)
    return data

def chart(rows,start,name):
    w,h=1320,494
    margin=60
    bg=Image.new('RGB',(w,h),'#241f1d')
    d=ImageDraw.Draw(bg)
    title=face('sans',470,23)
    label=face('mono',410,15)
    legend=face('sans',440,16)
    d.text((margin,13),'Projected edge travel',font=title,fill='#eee8de')
    d.text((353,19),'Peak     97%     85%     Median',font=legend,fill='#db9c73')
    d.text((778,19),'Title clearance',font=legend,fill='#81dbb9')
    sz=(w-2*margin)/(len(rows)-1)
    floor=285
    for level in (.0,1.,2.,4.,8.,16.,32.,64.,128.,256.):
        y=floor-28.*math.log2(1.+level)
        if level==0:y=floor
        d.line((margin,y,w-margin,y),fill='#473933')
        d.text((margin-9,y),str(int(level)),anchor='rm',fill='#aaa094',font=label)
    for t in range(start,len(rows)+start):
        x=margin+(t-start)*sz
        if t%10==0:
            d.line((x,51,x,h-38),fill='#3a302b')
            d.text((x,h-17),str(t),anchor='mm',fill='#c1b4a9',font=label)
    for i,c in enumerate(('#804931','#ca6448','#ef915c','#fcd6a1')):
        d.line([(margin+k*sz,floor-28.*math.log2(1.+entry['cross'][3-i]))
                for k,entry in enumerate(rows)],fill=c,width=2)
    y0=392.
    d.line((margin,y0,w-margin,y0),fill='#63463a')
    for s,col in ((0,'#83dab7'),(1,'#366f66')):
        for k,r in enumerate(rows[:-1]):
            if 'margin' not in r or 'margin' not in rows[k+1]:continue
            y=lambda q:y0-clamp(q['margin'][s],-70,96)
            d.line((margin+k*sz,y(r),margin+(k+1)*sz,y(rows[k+1])),fill=col,width=2)
    bg.save('proof/'+name+'.png',compress_level=2)

if __name__=='__main__':
    guard.budget(ROOT,10)
    name=sys.argv[1] if len(sys.argv)>1 else 'travel'
    rows=scan(banks,0,190,Atlas())
    exportjson('test/'+name+'.json',rows)
    chart(rows,0,name)
    print('f     speed85   normal50,85,97,max   title clearance   tip')
    for k in (0,6,25,48,57,61,63,64,65,68,70,72,74,75,76,78,79,80,81,83,84,86,87,88,89,90,91,92,95,101,135,156,169,186):
        row=rows[k]
        print(k,row['speed'][1],row['cross'],row.get('margin',''),row.get('tip',''))
    print('min on title',min(min(r['margin']) for r in rows[0:63]))
    print('min on claim',min(min(r['margin']) for r in rows[91:160]))

