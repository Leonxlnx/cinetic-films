"""Legibility and contact at a 390 px player width, with numbers from the same camera."""
from hint import *
import hint
from unittest.mock import patch
import contextlib

class Challenge:
    def __init__(self,index):
        assert index in (1,2)
        self.index=index
        self.scale=[2.17,2.31,2.295][index]
        self.left=242.
        self.top=908.46-358.*self.scale
    def point(self,x,y):
        return self.left+x*self.scale,self.top+y*self.scale
    def camera(self,q):
        original=hint_camera(q)
        if self.index==1:return original
        focus=ramp(q,845.,918.)*(1.-ramp(q,970.,1006.))
        x,y,_=original['aim']
        z=original['extent'][1]
        return view(x+22.*focus,mix(y,505.,focus),z+.066*focus)
    def cursor(self,q):
        # The pointer settles in empty space precisely between the hot text
        # and the shortcut. Its tail clears the keycap and the action label.
        travel=ease(q,784.,834.,1.75)
        scull=ease(q,858.,893.,1.85)
        select=ease(q,884.75,909.75,1.9)
        tx,ty=self.point(276.3,87.)
        x=1102.-787.*travel-74.*sin(pi*travel)+115.*scull+(tx-430.)*select
        y=491.+489.*travel-124.*sin(pi*travel)-500.*scull+(ty-480.)*select
        return x,y,self.top+116.*self.scale>y
    def keystroke(self,st,q,cam):
        contact=q-JUMP
        if q<922. or contact>28.:return
        into=ease(q,922.,961.,2.15)
        bow=pulse(q,957.,9.)
        out=ease(contact,8.,26.)
        pressure=ramp(contact,-5.7,-.1)*(1.-ramp(contact,1.9,10.))
        x0,y0=self.point(337.,93.)
        start=self.scale*64./416.
        x=mix(x0,1426.,into)+11.*bow+690.*out
        y=mix(y0+start*37.,487.,into)-82.*sin(pi*into)-57.*out
        z=mix(start,1.02,into)+.065*bow-.019*pressure
        alpha=ramp(q,922.,932.)*(1.-ramp(contact,12.,23.))
        st.key(x,y,z,-19.*sin(pi*into)+2.*bow+12.*out,pressure,alpha,0.,cam)
    def motion(self,st,q):
        shade=ease(q,833.,881.)
        st.open(tuple(mix(31.,n,shade) for n in (8,12,16)))
        cam=self.camera(q)
        hot=step(q,831.,839.)
        x,y,hit=self.cursor(q)
        if hot<1.:st.full(st.ui('down',top='12',mode='down'),camera=cam)
        if hot>0.:st.full(st.ui('active',top='12',mode='hover-arrow'),camera=cam,opacity=hot*(1.-.946*shade))
        scale=ramp(q,837.,842.)
        if scale>0.:
            coords=dict(MENU_SCALE=self.scale,MENU_AT=(self.left,self.top),TIP_SIZE=(1200.,964.))
            with patch.multiple(hint,**coords):
                hover=hint.tip(st,('trial',self.index,hit),hit)
                st.draw(hover,hint.TIP_SIZE,(0.,14.*(1.-scale),0.),anchor=(0.,0.),camera=cam,opacity=scale)
        arrow(st,x,y,1.08,ramp(q,773.,786.)*(1.-ramp(q,925.,943.)),cam)
        self.keystroke(st,q,cam)
    def metrics(self):
        points=[]
        from letter import width
        for q in np.arange(838.,1006.1,.125):
            xy=self.cursor(q)
            cam=self.camera(q)
            x,y,_=cam['aim']
            z=cam['extent'][1]
            h=24.*self.scale*z*390/1920
            t=26.*self.scale*z*390/1920
            command=83.+width('Go To / Accept',26.,MENU)
            points.append(dict(q=q,active=xy[2],header=h,command=t,
                  left_gap=((276.3-command)*self.scale-6.)*z*390/1920,
                  right_gap=((305.-276.3)*self.scale-54.)*z*390/1920,
                  top=540.+(self.top-y)*z,bottom=540.-(908.46-y)*z))
        sub=[r for r in points if r['q']>=912.]
        measure={key:round(float(min(r[key] for r in sub)),2) for key in ('header','command','left_gap','right_gap','top','bottom')}
        measure['active']=float(next(r['q'] for r in points if r['active']))
        return measure

def proofs():
    st=Stage(Device(960,1.5))
    keys=[842,864,899,910,928,939,956,982,1006]
    cols=[None,Challenge(1),Challenge(2)]
    board=Image.new('RGB',(3*395,len(keys)*237),(9,12,16))
    pen=ImageDraw.Draw(board)
    for i,scenario in enumerate(cols):
        if scenario:print(i,scenario.metrics(),flush=True)
        for j,k in enumerate(keys):
            budget(ROOT)
            show=hint.hint if scenario is None else scenario.motion
            pic=st.lens.output(lambda t,tm:show(st,t*60.),k/60.,2,.502)
            tile=Image.fromarray(cv.resize(pic,(390,219),interpolation=cv.INTER_AREA))
            board.paste(tile,(i*395,j*237))
            pen.text((i*395+2,j*237+220),f"{'ABC'[i]}   {k}",(167,188,222))
    board.save(ROOT/'research/keys-390.png')
if __name__=='__main__':proofs()
