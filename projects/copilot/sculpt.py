"""Lift the exact accepted code outlines from the editor, then hinge them on the first rib."""
from register_test import Comparison
from transfer import *
from diecut import X0,X1,Y0,Y1,build
import argparse

# yaw, pitch, roll, thickness, bevel in the same 106-unit type gauge.
EDITIONS={1:(30.,-17.,-4.9,10.7,.67),2:(-27.,17.,5.6,12.5,.57),3:(-20.,-16.,-4.4,14.4,.74)}
EDITIONS.update({4:(-31.,14.,-5.6,14.1,.72),5:(-23.5,21.,-4.4,13.6,.49),6:(32.,-9.,.9,12.4,.54)})

class Numeral:
    def __init__(self,lens):
        # The result uses the same HarfBuzz drawing coordinates as the code.
        self.ctx=ctx=lens.ctx
        instance(*EDITOR)
        table,faces,summary=build(TEX/('mona-%d-%d-%d.ttf'%EDITOR))
        self.details=summary
        self.p=p=ctx.program(vertex_shader=source('cast.vert'),fragment_shader=source('cast.frag'))
        self.mesh=ctx.vertex_array(p,[(ctx.buffer(np.asarray(table,'f4')),'4f 4f','section','rim')],
                                   ctx.buffer(np.asarray(faces,'u4')))
        send(p,gauge=(X0,X1,Y0,Y1),atlas=1)
    def draw(self,st,f,die,slit,progress,cam,method):
        _,_,_,depth,radius=EDITIONS[method]
        stock=ease(f,25.9,38.2,1.86)*(1.-ease(f,46.6,55.25,1.99))
        st.press.atlas.use(1)
        value=tint(Number,0xEDFEDB,ramp(f,27.,43.))
        rgb=tuple((value>>j&255)/255. for j in (16,8,0))
        send(self.p,**cam,ink=rgb,unfold=f,progress=progress,die=die,slit=slit,
             thickness=depth*stock,rounding=radius*stock,edition=method,accent=stock)
        self.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        self.ctx.depth_func='<='
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.mesh.render()
        self.ctx.enable_only(gl.NOTHING)
class Study(Comparison):
    def __init__(self,lens):
        super().__init__(lens)
        self.numeral=Numeral(lens)

def optical(f,method):
    cam=press_view(f,ease(f,48.,89.,2.16))
    amount=ease(f,26.8,43.2,1.82)*(1.-ease(f,48.2,68.1,2.1))
    yaw,pitch,roll,depth,_=EDITIONS[method]
    cam['turn']=cam['turn']@mat(pitch*amount,yaw*amount,roll*amount)
    x,y,z=cam['aim']
    shift=58.*pulse(f,55.8,5.9)*(1.-ramp(f,66.,74.)) if method>=4 else 0.
    cam['aim']=(x-12.*sin(radians(yaw))*amount-shift,y+18.*sin(radians(pitch))*amount,z)
    return cam

def dimensions(f):
    scale=ease(f,27.,46.,2.22)
    size=1.+7.1*scale
    x=mix(NUMBER_X,987.,scale)
    y=mix(NUMBER_Y,540.,scale)
    die=(x+size*((X0+X1)*.5-90.),y+size*((Y0+Y1)*.5-71.5),(X1-X0)*size,(Y1-Y0)*size)
    progress=max(0.,(f-48.)/31.0)
    slit=23.+19.*(1.-ease(f,58.,89.,1.7))
    return die,slit,progress
def release(st,q,method=2):
    f=q-PRESS
    if not method:return contact(st,q)
    if f<24.:
        ink_motion(st,q)
        return
    if f>=89.:
        press_motion(st,q)
        return
    bg=ease(f,27.,41.)
    st.open(tuple(mix(31.,n,bg) for n in (8,12,16)))
    if f<42.:
        im=st.ui('accept',top='12',bottom='12',row=BOTTOM+.24,mode='blank',hot=BOTTOM,blink=1.)
        st.full(im,camera=proof_camera(f),opacity=1.-bg)
    cam=optical(f,method)
    die,slit,progress=dimensions(f)
    if f>=36.:
        timing=(progress,1.9,ramp(f,27.,43.),0.)
        cut=clip((f-82.)/38.+.03)*2.34
        st.test.draw(q/60.,cam,split=(2.6,cut),splitDelay=.0756,
              spread=(.31,.31),light=.17,slit=slit,wind=0.,curl=.41,die=die,dieTime=timing)
    if f<59.6:st.numeral.draw(st,f,die,slit,progress,cam,method)
def panels(keys=(31,35,39,43,47,51,54,57,60),width=384,styles=(1,2,3),samples=1,name='metal'):
    st=Study(Device(width,1.5))
    print(st.numeral.details,flush=True)
    h=width*9//16
    board=Image.new('RGB',(len(styles)*(width+5),len(keys)*(h+18)),(12,16,20))
    pen=ImageDraw.Draw(board)
    for row,k in enumerate(keys):
        for col,j in enumerate(styles):
            budget(ROOT)
            pic=st.lens.output(lambda t,tm:release(st,t*60.,j),(k+PRESS)/60.,samples)
            x=col*(width+5);y=row*(h+18)
            board.paste(Image.fromarray(pic),(x,y));pen.text((x+1,y+h+1),f'{k}    {j}',(167,186,211))
    board.save(ROOT/'research'/(name+'.png'))
def moving():
    from double import episode
    lens=Device(640,1.5)
    st=Study(lens)
    episode('contact-numeral',st,release,1550,1658,2,5)
if __name__=='__main__':panels()
