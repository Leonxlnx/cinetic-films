from notes import *
import re
import cv2 as cv
cv.setNumThreads(1)
def apple():
    # Keep Apple's source path and aspect ratio. Remove only transparent margins.
    raw=(C/'brand.html').read_text('utf8')
    match=re.search(r'<svg.*?</svg>',raw[raw.index('globalnav-link-apple'):],re.S)
    assert match and 'viewBox="0 0 14 44"'in match[0]
    svg=sk.SVGDOM.MakeFromStream(sk.MemoryStream(match[0].encode()))
    s,c=M.begin(14,44,55)
    svg.render(c)
    a=M.pixels(s)[:,:,3].copy()
    y,x=np.where(a>0)
    return np.ascontiguousarray(a[y.min()-7:y.max()+8,x.min()-7:x.max()+8])
def detached(s,k,ls,em=396):
    tex,w=alpha(s,k,ls,em,1.61)
    n,labels,stats,centers=cv.connectedComponentsWithStats(np.uint8(tex>64))
    pieces=[]
    for i in range(1,n):
        x,y,a,b,area=stats[i]
        if max(a,b)<.22*em and min(a,b)>.08*em:
            theta=(centers[i]+.5-np.array([tex.shape[1],tex.shape[0]])*.5)/em
            radius=sqrt(area/pi)/em
            pieces.append((theta,radius))
            tex[y-1:y+b+1,x-1:x+a+1]=0
    return tex,w,sorted(pieces,key=lambda item:item[0][0])
INK=0x1b1b1e
TYPE={
  'right':('Right','Semibold',-.028),
  'to':('to the','Semibold',-.028),
  'point':('point.','Semibold',-.028),
  'writing':('Writing','Semibold',-.034),
  'tools':('Tools','Semibold',-.034),
  'intelligence':('Apple Intelligence','Semibold',-.023)
}
def word(key,em,x,y):
    return (key,float(em),np.array([x,y],float))
def line(keys,em,y,x=960.,gap=.192):
    widths=np.array([labelshape(*TYPE[k])[1]*em for k in keys])
    start=x-(widths.sum()+(len(keys)-1)*gap*em)/2.
    return [word(k,em,start+widths[:i].sum()+i*gap*em+widths[i]*.5,y)for i,k in enumerate(keys)]
def layout_tag(style):
    if style==1:
        return line(['right','to'],235.,373.,868.)+line(['point'],278.,664.,1141.)
    if style==2:
        return line(['right','to'],275.,330.)+line(['point'],360.,712.)
    return line(['right','to','point'],211.,541.)
def layout_brand(style):
    if style==6:return line(['writing','tools'],237.,450.)+line(['intelligence'],115.,684.)
    return line(['writing','tools'],215.,527.)+line(['intelligence'],103.,749.)
def layout_identity(c):
    points=[]
    for key,em,center in c:
        _,w,dots=signature_forms(key)
        for offset,r in dots:points.append((center+offset*em,r*em))
    if len(points)!=3:raise AssertionError((c,points))
    return points
@lru_cache(None)
def signature_forms(key):
    return detached(*TYPE[key])
def spot(t,p):
    return .081*sin(t*4.4+p*.72)
def typed_motion(start,end,alpha,bow):
    return mix(start,end,alpha)+np.array([0.,bow*sin(pi*alpha)])
def stop_point(word):
    key,em,pos=word
    name,face,tracking=TYPE[key]
    dot=outline(name+'.',face,tracking)[1][-1]
    offset=(dot.max(axis=0)+dot.min(axis=0))*.5+[-.5*g.width(name,1.,face,tracking),.302]
    radius=.25*sum(dot.max(axis=0)-dot.min(axis=0))
    return pos+em*offset,radius*em
class Signature(Operating):
    right_stop=True
    tap_ending=True
    def signature_load(self):
        if 'apple'in self.textures:return
        mark=apple()
        self.aspect=mark.shape[1]/mark.shape[0]
        self.texture('apple',mark,4)
        for key in TYPE:
            tex,w,dots=signature_forms(key)
            self.texture('signature-'+key,tex,6)
    def draw_word(self,word,amount,anchor=None,color=INK,pull=1.,chromatic=0.):
        if amount<=0:return
        key,em,pos=word
        tex,advance,dots=signature_forms(key)
        w,h=tex.shape[1]/396.,tex.shape[0]/396.
        ink=anchor if anchor is not None else dots[0][0][0]/w+.5 if dots else .5
        # The second phrase springs from the place "Right." leaves behind.
        edge=mix(.715,.442,ramp(amount,.21,.76))if key=='to' and self.t<38.0 else .27
        self.art('signature-'+key,pos,(w*em,h*em),mode=7,col=color,sweep=(amount,ink),
                 shade=(pull,edge),glow=chromatic,ink_cap=.91 if key=='intelligence' else .22 if key=='point' else 0.)
    def sign(self,t,style=0):
        self.signature_load()
        claim=layout_tag(style)
        name=layout_brand(style)
        key=layout_identity(claim)
        final=layout_identity(name)
        self.prepare(t)
        pause=getattr(self,'right_stop',False)
        entries=[(35.482,35.879),(36.014,36.548),(36.112,36.708)] if pause else [(35.624,36.132),(35.915,36.60),(36.076,36.699)]
        for i,k in enumerate(claim):
            entrance=ramp(t,*entries[i])
            leave=ramp(t,38.063+.068*i,38.718+.06*i)
            self.draw_word(k,entrance*(1.-leave),anchor=.0 if i==1 else None,pull=.82,
                           chromatic=.0 if i!=2 else .984)
        if style!=6:
            age=ease(t,38.72,39.438,1.61)
            h=127.*age
            if age>.001:self.art('apple',(960.,284.),(h*self.aspect,h),opacity=ramp(t,38.72,38.944))
        for i,k in enumerate(name):
            enter=ease(t,38.775+.112*i,39.477+.159*i,1.73)if i!=2 else ease(t,39.267,40.431,1.73)
            self.draw_word(k,enter,anchor=.0 if i==1 else None,pull=.77,chromatic=.989 if i==2 else .0)
        for i in range(3):
            start=np.array([960.+(i-1)*223.,540.])
            point,r=key[i]
            last,rr=final[i]
            rise=ease(t,35.402+.248*i,36.076+.246*i,1.78)
            end=ease(t,38.374+.055*i,39.117+.12*i,1.68)if i!=2 else ease(t,38.441,39.887,1.73)
            if pause and i==0:rise=ease(t,35.304,35.79,1.71)
            if pause and i==2:rise=ease(t,35.62,36.536,1.44)
            h=mix(59.,r,rise)
            if pause and i==1:
                a=ease(t,35.45,35.842,1.78)
                b=ease(t,35.992,36.229,1.61)
                pos0,r0=stop_point(claim[0])
                pos=typed_motion(start,pos0,a,-9.)
                pos=typed_motion(pos,point,b,-6.)
                pos[0]+=66.*sin(pi*b)
                h=mix(mix(59.,r0,a),r,b)
                rise=a-.77*sin(pi*b)
            else:
                pos=typed_motion(start,point,rise,[-98.,12.,86.][i])
                if i==1:pos[0]+=48.*sin(pi*rise)
            pos=typed_motion(pos,last,end,[-137.,-115.,144.][i])
            h=mix(h,rr,end)
            shine=(1.-rise)*.93+.891*sin(pi*end)
            tone=INK
            if i>0:tone=g.tint(INK,0xac50e7 if i==1 else 0xff6131,ramp(t,36.194,36.64)*(1.-ramp(t,38.19,38.569)))
            if i==2:tone=g.tint(tone,0xef459c,ramp(t,39.51,40.236))
            if self.tap_ending and t>40.18:
                # The low notes and the pen catch repeat three beats at quarter speed.
                contact=40.5+.75*i
                bounce=max(.0,sin(pi*ramp(t,contact-.302,contact)))**1.05
                after=sin(pi*ramp(t,contact-.009,contact+.144))
                pos[1]+=-(31.-6.*i)*bounce+2.25*after
                h*=1.+.139*bounce+.025*after
                shine+=bounce*.79
            self.stamp(pos,h,shine,.09+.4*i,tone)
        return self.finish()
    def frame(self,t):return self.sign(t,self.look)
if __name__=='__main__':
    opt=args()
    check(Signature(opt.width,opt.look),opt)

