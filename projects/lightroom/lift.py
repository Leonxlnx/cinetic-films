"""One mask rises through the Matterhorn. All times are relative to the cue."""
from device import *
from mountain import Alpine
from headline import Headline
class Lift:
    def __init__(self,lens):
        self.lens=lens
        self.summit=Alpine(lens)
        self.type=Headline(lens)
        self.tracking=0
        self.last=None
    @staticmethod
    def pose(t):
        enter=1.-ease(t,-.22,.96,2.1)
        leave=ease(t,2.26,3.54,2.2)
        swing=ramp(t,.55,2.89)
        cx=.415+enter*.133+.014*swing+.041*leave
        cy=.048+enter*.234-.006*swing+.264*leave
        yaw=enter*1.1-.99+.92*swing+leave*1.2
        zoom=1.332+enter*.491-.044*swing-.173*leave
        roll=enter*-5.31+leave*3.1
        sun=(.656-.021*enter+.087*swing-.061*leave,.663-.298*enter-.017*swing-.184*leave)
        dark=-1.52-1.11*enter-.32*swing+.70*leave
        return (cx,cy,zoom,yaw,roll,*sun,dark,t+1.6)
    def open(self,t,t0,letters=True,design=0):
        m=self.summit
        cx,cy,zoom,yaw,roll,sx,sy,dark,now=self.pose(t)
        eye=camera(cx,cy,zoom,yaw=yaw,roll=roll)
        sun=(sx,sy)
        change=arrival(t,.0,.38,1.62)
        # A partial overlay at the start is the end of the actual selector
        # response. Developing colors travel in the direction of the ridge.
        neg=.76-1.61*ease(t,.062,.77,1.93)
        if design==1:neg=-1.2
        if design==2:neg=.86
        if design==3:neg=-1.2
        m.begin(eye,now=t+1.6,solar=sun,flip=neg,density=dark,rollInk=-.54,selected=.0,developer=max(t,0.) if design==3 else -1.)
        if letters:
            self.headline(t,design)
        m.summit()
        self.lens.style=dict(halation=.068,prism=.004+.025*pulse(t,.47,.176)+.021*pulse(t,2.65,.18),grain=.41)
    def headline(self,t,design=0,unfold=0.):
        headline=self.type;m=self.summit
        swing=ramp(t,.55,2.89)
        arriving=ease(t,-.15,1.25,2.02)
        rotate=ease(t,2.285,3.128,2.04)
        raise_=ease(t,2.35,3.09,2.29)
        fade=1.-ramp(t,2.90,3.28)
        a=[arrival(t,.23+i*.074,.923+i*.10,3.7) for i in range(3)]
        rising=1.-min(a)
        distance=(.208-.024*swing+.235*rising+.93*rotate)
        angle=-.154+.043*swing-.115*rising-.94*rotate
        x=.417+.008*swing-.018*rotate
        y=.066-.006*swing-.375*raise_
        gear=rotate
        fan=.0;stagger=.0
        track=getattr(self,'tracking',0)
        if track==1:
            gear=ease(t,2.442,3.056,2.68)
            distance+=.93*(gear-rotate)
            fan=.318*rotate*(1.-rotate)
        elif track==2:
            gear=ease(t,2.468,3.185,2.9)
            distance+=.93*(gear-rotate)-.027*ramp(t,2.379,2.682)
            fan=.232*rotate*(1.-rotate)
            angle+=.152*rotate
            stagger=.104*ramp(t,2.395,2.858)
        elif track==3:
            gear=ease(t,2.594,3.037,2.2)
            distance+=1.01*gear-.93*rotate-.094*ramp(t,2.384,2.635)
            fan=.244*rotate*(1.-rotate)
            stagger=.079*ramp(t,2.385,2.837)
        elif track==4:
            gear=ease(t,2.517,3.081,2.511)
            distance+=1.1*gear-.93*rotate-.043*ramp(t,2.379,2.647)
            fan=.259*rotate*(1.-rotate)
            angle+=.043*rotate
            stagger=.059*ramp(t,2.388,2.841)
        if unfold>.0:
            x+=.132*unfold
            y+=1.322*unfold
            angle+=.082*unfold
            distance+=.189*unfold
        if fade>.001:
            headline.draw(m,x=x,y=y,z=8.48,w=1.182,h=.439,angle=angle,pigment=.0,
                          arrive=tuple(a),ice=.53*rising+.88*rotate,spread=distance,turn=.011-.188*gear,
                          lateral=(-fan,.0,.916*fan),rising=(-stagger,0.,.61*stagger),
                          layers=12,polish=.83,opacity=fade,bend=.024+.56*rotate,edge=.30+.50*rotate)
        accent=arrival(t,.56,.885,2.37)
        f=accent*(1.-ramp(t,2.265,2.576))
        if f>.001:
            headline.draw(m,'lead',x=(.21+.003*swing),y=y-.222+.018*(1.-accent)-.075*rotate,z=8.54,w=.305,h=.097,pigment=.0,opacity=f)
def shots(keys,width=800,design=0):
    lens=Device(width);scene=Lift(lens)
    for k in keys:
        budget(ROOT)
        pic=lens.output(lambda t,tm:scene.open(t,tm,design=design),k/60.)
        Image.fromarray(pic).save(OUT/f'lift-{design}-{k}.png')
if __name__=='__main__':shots([0,24,36,49,66,108,140,155,165,183])
