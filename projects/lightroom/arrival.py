"""The exposure phrase and its question at the head of the edit."""
from first import *
from question import Question
from mountain import Alpine
class Arrival:
    def __init__(self,lens,style=0,choice=0,design=0,elements=None):
        self.lens=lens;self.ctx=lens.ctx
        self.alpine=Alpine(lens) if elements is None else elements
        self.gate=Gate(lens,self.alpine.sun,design)
        self.query=Question(lens,choice)
        self.style=style;self.choice=choice
        self.edging=True
    def mountain(self,t,tm,drop=False):
        gate=ease(t,2.53,3.588,1.87)
        settle=ramp(t,3.36,5.83)
        eye=camera(.542-.245*gate+.052*settle,.163+.096*ramp(t,2.331,2.628)-.023*gate+.039*settle,
                   1.4-.221*gate-.032*settle,yaw=-2.03*gate+1.29*settle,roll=-3.51*gate+2.63*settle)
        dawn=ramp(t,2.416,2.523)
        scatter=1.-ramp(t,2.58,3.17)
        solar=(.52+.167*gate-.004*settle,.307-.075*dawn+.318*gate+.062*settle)
        self.alpine.begin(eye,now=t+1.28,solar=solar,density=-1.42+.41*gate+.31*settle,developer=3.35,crest=(1.-dawn,.375+.49*dawn))
        self.query.place(t,tm,drop,self.style)
        if (t-2.385)*1.71>=1.01:self.alpine.summit()
        self.lens.style=dict(halation=.038+.093*scatter,grain=.49,prism=.0013+.011*scatter)
    def draw(self,t,tm,drop=False):
        if t<2.991:self.gate.draw(t,tm,self.mountain,self.edging,self.alpine.summit)
        else:self.mountain(t,tm,drop)
def stills(keys,width=800,style=0,choice=0,design=0,count=1):
    lens=Device(width);scene=Arrival(lens,style,choice,design)
    for k in keys:
        budget(ROOT)
        pic=lens.output(scene.draw,k/60.,count)
        Image.fromarray(pic).save(OUT/f'first-{choice}-{style}-{k}.png')
if __name__=='__main__':
    from question import compose
    compose(0)
    stills([0,4,8,15,21,37,51,93,136,138,140,142,144,146,148,150,152,154,157,167,174,181,187,192,201,211,219,223,227,234,242,246,254,287,323])
