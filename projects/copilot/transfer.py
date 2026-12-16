"""The accepted outline of 1 bends into the first rib. The flag and 2 turn away on opposite edges."""
from register import *
from diecut import X0,X1,Y0,Y1,build

NUMBER_X=caret(BOTTOM,'12')[0]+caret(BOTTOM,'12')[1]*.5
NUMBER_Y=540.-.24*ROW
# yaw, pitch, roll, thickness and edge radius in the 106 unit type gauge.
PROFILE=(-23.5,21.,-4.4,13.6,.49)

def press_view(f,bend):
    active=proof_camera(f)
    x,y,d=active['aim']
    yaw,pitch,roll=-18.,-39.,7.
    return view(mix(x,1080.,bend),mix(y,603.,bend),mix(active['extent'][1],2.81,bend),
                yaw*bend,pitch*bend,roll*bend,mix(2480.,1410.,bend))

class Numeral:
    def __init__(self,lens):
        # The result uses the same HarfBuzz drawing coordinates as the code.
        self.ctx=ctx=lens.ctx
        table,faces,summary=build(instance_path(*EDITOR))
        self.details=summary
        self.p=p=ctx.program(vertex_shader=source('cast.vert'),fragment_shader=source('cast.frag'))
        self.mesh=ctx.vertex_array(p,[(ctx.buffer(np.asarray(table,'f4')),'4f 4f','section','rim')],
                                   ctx.buffer(np.asarray(faces,'u4')))
        send(p,gauge=(X0,X1,Y0,Y1),atlas=1)
    def draw(self,st,f,die,slit,progress,cam):
        _,_,_,depth,radius=PROFILE
        stock=ease(f,25.9,38.2,1.86)*(1.-ease(f,46.6,55.25,1.99))
        st.press.atlas.use(1)
        value=tint(Number,0xEDFEDB,ramp(f,27.,43.))
        rgb=tuple((value>>j&255)/255. for j in (16,8,0))
        send(self.p,**cam,ink=rgb,unfold=f,progress=progress,die=die,slit=slit,
             thickness=depth*stock,rounding=radius*stock,edition=5,accent=stock)
        self.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        self.ctx.depth_func='<='
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.mesh.render()
        self.ctx.enable_only(gl.NOTHING)

def optical(f):
    cam=press_view(f,ease(f,48.,89.,2.16))
    amount=ease(f,26.8,43.2,1.82)*(1.-ease(f,48.2,68.1,2.1))
    yaw,pitch,roll,depth,_=PROFILE
    cam['turn']=cam['turn']@mat(pitch*amount,yaw*amount,roll*amount)
    x,y,z=cam['aim']
    shift=58.*pulse(f,55.8,5.9)*(1.-ramp(f,66.,74.))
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
def contact(st,q):
    f=q-PRESS
    if f<24.:
        ink_motion(st,q)
        return
    if f>=89.:
        press_motion(st,q)
        return
    if not hasattr(st,'numeral'):st.numeral=Numeral(st.lens)
    bg=ease(f,27.,41.)
    st.open(tuple(mix(31.,n,bg) for n in (8,12,16)))
    if f<42.:
        im=st.ui('accept',top='12',bottom='12',row=BOTTOM+.24,mode='blank',hot=BOTTOM,blink=1.)
        st.full(im,camera=proof_camera(f),opacity=1.-bg)
    cam=optical(f)
    die,slit,progress=dimensions(f)
    if f>=36.:
        timing=(progress,1.9,ramp(f,27.,43.),0.)
        cut=clip((f-82.)/38.+.03)*2.34
        st.press.draw(q/60.,cam,split=(2.6,cut),splitDelay=.0756,
              spread=(.31,.31),light=.17,slit=slit,wind=0.,curl=.41,die=die,dieTime=timing)
    if f<59.6:st.numeral.draw(st,f,die,slit,progress,cam)
