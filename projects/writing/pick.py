from paragraph import *
from dataclasses import dataclass
from ink import mix,ramp,ease,pulse,arrival,spring
def transition(t,a,b,w=2):
    return ease(t,a,b,w)
POINTS=[.75,3.75,6.]
def layout(i):
    l,_,_,prefix,w,_=Entries[i]
    return np.array([prefix+w*.5,float(l)])
def viewtime(t):
    A=layout(0)
    B=layout(1)
    D=layout(2)
    a=transition(t,.08,.92,1.8)
    b=transition(t,2.77,3.61,1.82)
    c=transition(t,4.91,5.801,1.82)
    d=transition(t,7.63,8.84,1.84)
    k=0 if b<=.5 else 1 if c<=.5 else 2
    p=np.array([7.5,3.])
    center=p+(A-p)*a+(B-A)*b+(D-B)*c+(p-D)*d
    u0=(t-POINTS[k])
    growth=(transition(t,.24,.815,1.58)*(1.-transition(t,2.718,3.155,1.75))+
            transition(t,3.212,3.742,1.61)*(1.-transition(t,4.76,5.3,1.87))+
            transition(t,5.49,6.105,1.64)*(1.-transition(t,7.73,8.61,1.61)))
    travel=transition(t,.0,.78,1.62)*(1.-transition(t,7.873,8.97))
    blur=1.-abs(growth-.5)*2.
    zoom=102.+(78.+21.*pulse(t,.98,.69)-8.*c)*travel
    zoom+=91.*pulse(t,3.18,.24)+23.*pulse(t,5.34,.25)
    roll=((-7.+1.48*ramp(t,.83,2.55))*a+10.*b-9.*c)*(1.-d)
    roll+=7.*pulse(t,3.095,.27)-10.*pulse(t,5.36,.26)
    tilt=8.*sin(.934*t)*travel-25.*pulse(t,3.26,.243)+18.*pulse(t,5.276,.24)
    yaw=((-11.+20.*b-13.*c)+4.*sin(1.37*t))*travel
    drift=1.5*pulse(t,.93,.55)-1.4*pulse(t,2.951,.48)+1.4*pulse(t,3.62,.75)-1.4*pulse(t,5.27,.33)
    target=layout(k)
    projection=(target-center)*[zoom,zoom*1.36]
    spin=g.mat(tilt,yaw,roll)
    move=(spin@np.array([*projection,0.]))
    view=dict(spin=spin,move=move,eye=(0.,0.,0.),lens=2310.,focus=(0.,0.))
    return dict(view=view,em=zoom,k=k,force=growth,phase=t*2.08-.64+drift,u0=u0)
@lru_cache(None)
def dot_geometry(i):
    # The unmodified full stop is the last contour in the selected label.
    from press import outline
    ring=outline(HEADS[i])[1][-1]
    center=.5*(ring.min(axis=0)+ring.max(axis=0))
    radius=np.linalg.norm(ring-center,axis=1).max()+.003
    return (*tuple(center+np.array([4./512.,.302])),radius,[0.,.053,.028][i])

def raised_ink(i,u,force):
    # The second word throws its color back to the right, the third rocks
    # forward and settles. Both meet the original page at zero pressure.
    if not i or force<.00001:return None
    h=pulse(u,.007,.337)
    drift=ramp(u,-.064,[1.,1.24,1.88][i])
    amount=force*force
    if i==1:
        amount*=.76
        turn=(-8.+14.*drift,-18.+5.*drift,7.3-6.*drift)
        push=(9.+20.*h,-32.+53.*drift,-83.+16.*drift)
    else:
        turn=(8.-16.*drift,5.5-2.*drift,2.+1.78*h)
        push=(-18.,9.-26.*drift,-44.)
    return g.mat(*(amount*np.array(turn))),amount*np.array(push)
class Pick(Paragraph):
    mobile_ink=True
    def frame(self,t):
        self.ms.clear(.982,.985,.99,1.)
        self.gl.enable(gl.DEPTH_TEST|gl.BLEND)
        self.gl.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        state=viewtime(t)
        view=state['view']
        i=state['k']
        u=state['u0']; push=state['force']
        line,prefix,suffix,lef,w,r=Entries[i]
        wave=state['phase']
        action=raised_ink(i,u,push)if self.mobile_ink else None
        if action:view=dict(view,spin=action[0]@view['spin'])
        z=state['em']
        actor_width=self.text[i,1][1]
        height=min([426.,462.,360.][i],1410/actor_width)
        height*=1.+.054*pulse(u,.074,.27)-.041*ramp(u,.20,1.6)
        hero_em=mix(z*w/actor_width,height,push)
        hero_w=actor_width*hero_em
        left=-hero_w*.5
        right=-left
        selected=0.
        cam=dict(clock=t,look=self.look,pivot=lef+w/2.,em=z,lead=1.36,phase=wave,force=push,
                 head=hero_w,printed=w,contour=.186,selected=selected,**view)
        for j in range(len(Lines)):
            cam['mark']=ramp(t,.0,.215)if j==2 else ramp(t,3.01,3.185)if j==4 else ramp(t,5.193,5.338)if j==6 else .0
            if j==line:
                for part in ('left','right'):self.typefield(j,part,0,cam)
            else:self.typefield(j,'all',j-line,cam)
        hero=[(left,0,0,hero_em,0,0),(right,0,0,hero_em,0,0)]
        strength=push*(1.-.33*ramp(u,.25,1.15))
        lift=push*min(1.,pow(push,.7))*(1.+.12*cos(3*u))
        x=[-65.,52.,-68.][i]*lift
        y=[16.,19.,14.][i]*lift
        relief=np.array([x,y,-130.*lift])
        if action:relief+=action[1]
        if strength>0.001:
            self.draw(f'press{i}',self.ms,n=-1,leftX=left,em=hero_em,t=t,look=self.look,relief=relief,sway=.63*strength,dotDisk=dot_geometry(i)if i and self.mobile_ink else (0.,0.,0.,0.),**view)
        self.draw_strip(i,1,hero,t,view,20)
        return self.finish()
if __name__=='__main__':
    opt=args()
    check(Pick(opt.width,opt.look),opt)

