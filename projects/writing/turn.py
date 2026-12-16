from opening import *
NEG=(.0069,.0076,.0102)
POS=(.982,.985,.99)
PULL=5.31666666667
WORD='after a fair bit of'
def forth_info():
    left=M.X+g.width('and ',M.FONT,Body,Tracking)+Tracking*M.FONT
    w=g.width('forth,',M.FONT,Body,Tracking)
    return left+w*.5,M.Y+M.LH,w
class Front(Opening):
    dark_turn=1
    def approach(self,t):
        self.prepare(t)
        _,w,_=self.lead_load('okay')
        # The punctuation keeps moving. The rest of the line has to make room.
        shrink=ease(t,1.695,2.184,1.89)
        intro=ease(t,1.743,2.342,1.59)
        exit=ease(t,2.392,2.972,1.77)
        prologue=mix(382.,326.,shrink)
        x=mix(942.-.4495*382.,902.,shrink)
        y=mix(540.,327.,shrink)
        turn=mix(0.,-2104.,exit)
        view=align((0.,0.),(turn+x-960.,y-540.),g.mat())
        self.solid('okay',prologue,view,push=(0.,0.,0.),flex=.0)
        # One continuous row is bent from its original leading edge.
        size=201.
        tag='phrase'
        wword,hword,advance=self.label(tag,WORD,'Display',-.024,em=375,h=1.56)
        center=np.array([887.+turn,690.])
        self.art(tag,center,(wword*size,hword*size),mode=7,sweep=(intro,.086),shade=(1.,.208))
        for i in range(3):
            start=np.array([942.+382.*(.5*w-.4495+.143+.31*i),540.+.213*382.])
            end=center+np.array([(advance*.5+.144+.31*i)*size,.213*size])
            age=ease(t,1.692+.064*i,2.102+.064*i,1.81)
            dot=typed_motion(start,end,age,124.-43.*i)
            self.stamp(dot,.09*mix(382.,size,age),.33+.64*sin(pi*age),.09+.405*i)
    def single(self,t,k,pos,z,angle,twist,relief):
        spin=g.mat(0.,twist,angle)
        view=align((0.,0.),pos,spin)
        self.solid(k,z,view,push=relief,flex=.48)
    def kinetic(self,t):
        self.t=t
        x1=ease(t,2.394,3.051,1.76)
        x2=ease(t,3.31,3.971,1.84)
        x3=ease(t,3.971,4.658,1.82)
        relax=ease(t,4.834,PULL,1.94)
        night=self.dark_turn and 2.394<=t<4.64
        self.inverse=False
        if t<2.823:self.approach(t)
        else:self.prepare(t,POS)
        if night:
            if 'coverage'not in self.textures:self.texture('coverage',np.full((2,2),255,'uint8'),1)
            coverBack=ease(t,2.342,2.987,1.546)
            left=2036.-2164.*coverBack
            self.art('coverage',(left+1536.,540.),(3072.,1996.),col=0x141419,tilt=-4.5)
            self.inverse=True
        if t<3.948:
            x=(1.-x1)*1964.-2406.*x2+57.*pulse(t,3.149,.398)
            y=(1.-x1)*69.-98.*x2
            tilt=mix(-4.,5.4,x2)+6.*x1
            zoom=(575.+71.*x1)*(1.+.321*x2)
            pull=.208+.417*(1.-x1)+.54*x2
            self.single(t,'back',(x,y),zoom,tilt,9.+23.*(1.-x1),(-pull,.087,-pull))
        if 3.253<t<4.597:
            pos=(1383.*(1.-x2)+1529.*x3,37.*(1.-x2)-66.*x3)
            z=316.+116.*pulse(t,3.953,.216)
            self.single(t,'and',pos,z,0.,0.,(.041,.032,-.062))
        if night and t>4.031:
            # The page takes the last letter of the conjunction before the
            # first face arrives. No part of "and" can print on the light side.
            coverForth=ease(t,4.031,4.599,1.565)
            leading=-128.+2170.*coverForth
            self.art('coverage',(leading-1536.,540.),(3072.,1996.),mode=8,tilt=4.5)
        if t>3.957:
            self.inverse=False
            x=-2288.*(1.-x3)+87.*pulse(t,4.693,.198)
            z=mix(617.,552.,relax)
            a=1.-relax
            move=z*(1.-x3)*.07
            self.single(t,'forth',(x,move),z,a*(-4.7+6.*x3),a*(-11.-18.*(1.-x3)),(.269*a,-.072*a,-.246*a))
        self.inverse=False
        return self.finish()
    def entry(self,t):
        if t<1.66667:return self.begin(t,take=2)
        if t<2.394:
            self.approach(t)
            return self.finish()
        if t<PULL:return self.kinetic(t)
        x,y,w=forth_info()
        u=ease(t,PULL,6.353,1.725)
        zoom=g.zoom(552./M.FONT,2.25,u)
        view=[mix(x,M.W*.5,u),mix(y,M.H*.5,u),zoom,.029*sin(pi*u)]
        # The first word is still larger than the original UI pixels.
        key=self.lead_load('forth')[0]if t<5.867 else None
        return self.app(t,view=view,word=key)
    def frame(self,t):
        if t<6.353:return self.entry(t)
        return Return.frame(self,t)
if __name__=='__main__':
    opt=args()
    stage=Front(opt.width,2)
    stage.dark_turn=opt.look
    print(forth_info())
    check(stage,opt)

