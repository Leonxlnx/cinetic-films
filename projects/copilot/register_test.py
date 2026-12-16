"""Compare the release of 12 with one color layer folding under the numeral."""
from transfer import *
from unittest.mock import patch
import press,transfer
from paper import edge,fan
from geometry import bernstein

BRANCH='''
        if(dieTime.y>1.5){
            float group=mix(floor(k*6.)/6.,floor(k*12.)/12.,cut);
            float delay=group+.095*float(i==0);
            float first=min(1.,step(.002,delay));
            float life=progress-.232-.327*delay;
            float phase=smoothstep(.0,.187,life);
            if(first>.5){
                float hang=1.-phase;
                q.x-=hang*turnOver*1050.*group;
                q.z-=hang*(116.+84.*group);
                q.y+=hang*side*(26.+41.*sin(phase*3.14159265))*y;
                q.z+=68.*sin(phase*3.14159265)*y;
            }
        }
'''

RELEASE='''
        if(dieTime.y>1.5)emerge=t-.232-.327*delay;
'''

def variant(name):
    txt=source(name)
    if name=='press.vert':
        a=txt.index('    }\n    where=q;')
        txt=txt[:a]+BRANCH+txt[a:]
    if name=='press.frag':
        a=txt.index('        if(emerge<=0.')
        txt=txt[:a]+RELEASE+txt[a:]
        txt=txt.replace('float delay=stepid+.11*float(side<0.);','float delay=stepid+.095*float(side<0.);')
    return txt
def hinge(st,material,center,size,f,cam,method):
    # The arms of the old number turn behind the stem. The disappearing
    # edge follows the same nonlinear shift as the growing first leaf.
    progress=clip((f-48.)/31.)
    bend=ramp(progress,0.,1.)
    radiance=sin(pi*bend)
    ink=tint(Number,0xEDFEDB,ramp(f,27.,43.))
    body=(12.1,.5*(Y0+Y1)-71.5)
    for j,(u,v) in enumerate([(0.,X0+.35),(74.,180.)]):
        s=-1. if j==0 else 1.
        shift=ease(f,45.6+.47*j,56.+1.72*j,1.96)
        if shift>=1.:continue
        pos=1.-float(j)
        front=mix((v if j==0 else u),X0 if j==0 else X1,shift)
        x=center[0]+size*(front-90.)
        y=center[1]
        z=0.
        if method==2:
            yy=(.24 if j==0 else .5)
            guide=bernstein(yy)@np.array(edge(fan(6)[0][0 if j==0 else -1],1,.228718))
            tx=radiance*(97.*sin(yy*pi)-48.*yy)
            ty=radiance*((1.-bend)*(Y1-Y0)*size*.48-28.*yy)
            x=mix(x+tx,guide[0],bend)
            y=mix(y+ty,guide[1]+42.+(.5-yy)*(Y1-Y0)*size,bend)
            z=mix(z+radiance*(38.*sin(.23)+19.+89.*yy),-24.,bend)
        if method==3:
            x+=112.*s*shift
            y-=91.*shift
            z-=164.*shift
        rotation=mat(-5.*shift,91.*shift*s,-3.6*shift*s)
        shade=1.-.33*shift*shift
        pigment=tuple(float(i)*shade/255. for i in ((ink>>16)&255,(ink>>8)&255,ink&255))
        st.draw(material,(v-u,143.),(x,y,z),rot=rotation,anchor=(pos,.5),
                z=size,ink=pigment,opacity=1.-ramp(shift,.78,.994),camera=cam,
                crop=(u/180.,0.,(v-u)/180.,1.))
class Comparison(Stage):
    def __init__(self,lens):
        super().__init__(lens)
        with patch.object(press,'source',variant):
            self.test=Press(self.lens)
        self.normal=self.press

def run(st,q,style=2):
    if style==0:contact(st,q);return
    f=q-PRESS
    if not 36.<=f<89.:
        contact(st,q)
        return
    original=st.normal.draw
    def press_on_top(t,cam,**kwargs):
        die=kwargs['die']
        size=die[3]/(Y1-Y0)
        center=(die[0]-size*((X0+X1)*.5-90.),die[1]-size*((Y0+Y1)*.5-71.5))
        hinge(st,st.glyph('12'),center,size,f,cam,style)
        if style in (2,3):
            a,_,c,d=kwargs['dieTime']
            kwargs['dieTime']=(a,1.9,c,d)
            return st.test.draw(t,cam,**kwargs)
        return original(t,cam,**kwargs)
    with patch.object(transfer,'rest',lambda *args:None),patch.object(st.press,'draw',press_on_top):
        contact(st,q)

def panels(keys,styles=(0,1,2),gate=384):
    st=Comparison(Device(gate))
    h=gate*9//16
    board=Image.new('RGB',(len(styles)*(gate+5),len(keys)*(h+18)),(12,16,20))
    pen=ImageDraw.Draw(board)
    for row,k in enumerate(keys):
        for col,j in enumerate(styles):
            budget(ROOT)
            pic=st.lens.output(lambda t,tm:run(st,t*60.,j),(k+PRESS)/60.)
            x=col*(gate+5);y=row*(h+18)
            board.paste(Image.fromarray(pic),(x,y));pen.text((x+1,y+h+1),f'{k}    {j}',(167,186,211))
    board.save(ROOT/'research/hinge-a.jpg',quality=97,subsampling=0)
if __name__=='__main__':panels([48,52,55,58,61,65,68],(0,2,3))
