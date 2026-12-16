"""One Tab moves from line 7 to 23 through eight actual palette declarations."""
from hint import *
from register import PRESS,proof_camera
from press import color
import pleat
LAND=1318
ARRIVE=1299

def focus_row(q):
    a=step(q,1018.,1317.)
    # Equal travel through both palettes with eased shoulders.
    stop=.208
    if a<stop:u=.5*a*a/stop
    elif a>1.-stop:u=1.-stop-.5*(1.-a)**2/stop
    else:u=a-stop*.5
    return mix(TOP,BOTTOM+.24,u/(1.-stop))

def camera(q):
    start=hint_camera(JUMP)
    end=proof_camera(q-PRESS)
    open_=ease(q,1008.,1076.,2.05)
    close=ease(q,1235.,1320.,2.18)
    body=open_*(1.-close)
    swing=1.-2.*ease(q,1124.,1213.,1.86)
    slide=pulse(q,1168.,34.)
    zoom0=start['extent'][1]
    target=mix(start['aim'][0],849.-87.*slide,open_)
    aim=view(x=mix(target,end['aim'][0],close),
           y=mix(mix(start['aim'][1],540.,open_),end['aim'][1],close),
           z=mix(mix(zoom0,1.19+.23*slide,open_),end['extent'][1],close),
           yaw=-17.*swing*body,pitch=-16.*body,roll=(-13.5*swing+11.*slide)*body,
           d=2480.-770.*body)
    return aim,body

class Travel:
    def __init__(self,st):
        lens=st.lens
        self.ctx=ctx=lens.ctx
        self.st=st
        self.p,self.mesh=lens.program('traverse.frag','traverse.vert',75,14)
        send(self.p,**{f'leaf{k}':color(c) for k,c in enumerate(pleat.leaf)},
                    **{f'iris{k}':color(c) for k,c in enumerate(pleat.iris)})
    def long_page(self):
        def draw(c):
            c.save()
            c.translate(0.,.5*ROW-540.)
            compose(c,row=1,top='12',bottom='6',mode='review',hot=BOTTOM,insert=1.,hint=1.)
            c.restore()
        return self.st.make('page',(1920,30*ROW),min(self.st.res,1.72),draw)
    def draw(self,q):
        page=self.long_page()
        page.use(0)
        lens,action=camera(q)
        send(self.p,**lens,bend=action,passage=action,icon=0,row=focus_row(q),
            overlay=0,expose=.054+.946*ease(q,1006.,1023.))
        self.ctx.enable_only(gl.DEPTH_TEST)
        self.ctx.depth_func='<='
        self.mesh.render(instances=30)
        send(self.p,overlay=1)
        self.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.mesh.render(instances=8)
        self.ctx.enable_only(gl.NOTHING)
def passage(st,q):
    st.open((31,31,31))
    if not hasattr(st,'travel'):st.travel=Travel(st)
    st.travel.draw(q)
    if q<1035.:
        c=hint_camera(JUMP)
        p=ease(q,1006.,1016.)
        if p<1.:
            im=tip(st,'tooltip1',True)
            st.draw(im,TIP_SIZE,(0.,-23.*p,0.),anchor=(0.,0.),camera=c,opacity=1.-p)
        hint_key(st,q,c)
def stills(keys,name='travel-a'):
    st=Stage(Device())
    for k in keys:
        budget(ROOT)
        p=st.lens.output(lambda t,tm:(hint if k<=JUMP else passage)(st,t*60.),k/60.)
        Image.fromarray(p).save(OUT/(f'{name}-{k}.png'))
