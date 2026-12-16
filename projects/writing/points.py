from graph import *
GROUPS=[[(0,'all'),(1,'all'),(2,'left')],[(2,'right'),(3,'all'),(4,'left')],[(4,'right'),(5,'all')]]
# Counter centroids measured from the selected Inter outlines at 512 pixels per em.
HOLES=np.array([[1.3928,.0427],[1.2213,-.1931],[3.5064,.0884]])
DEST=np.array([-.385,-.033])
PERIOD=[.345,.604,.866]
LAND=[3.,3.375,3.75]
def advance(t,onset):
    return ease(t,onset-.67,onset,1.96)
def handoff(t,begin,end,origin,dest,dy):
    f=ease(t,begin,end,1.97)
    return mix(origin,dest,f)+[0.,dy*sin(pi*f)]
class Resolve(Graph):
    def position(self,t,i):
        p,z=self.origin(i)
        u=advance(t,2.088+.081*i)
        return mix(p,np.array([628.,(i-1)*240.72+540.]),u),mix(z,177.,u)
    def point(self,t,i):
        p,z=self.position(t,i)
        key,w,h,foot,r=self.cue[i]
        move=t-LAND[i]
        hole=HOLES[i]
        gap=ramp(t,PERIOD[i]-.214,PERIOD[i]+.37)
        origin=foot+np.array([.106,-.025])*gap
        if move<-.416:
            f=handoff(move,-.984,-.51,origin,hole,-.22)
        else:
            f=handoff(move,-.349,-.009,hole,DEST,-.085)
        stressed=ramp(move,-.966,-.516)-ramp(move,-.28,-.04)
        heated=ramp(t,PERIOD[i]-.214,PERIOD[i]+.37)
        glow=heated*(1.-ramp(move,-.061,.144))
        rf=r+.062*heated-.064*stressed
        rf+=.028*pulse(move,-.032,.121)
        radius=z*rf
        return p+z*f,radius,glow,stressed
    def resolve(self,t):
        cam1=ramp(t,1.396,2.31)
        cam2=ease(t,2.26,3.56,1.4)
        cam3=ramp(t,3.35,4.24)
        view=camera(pan=(960.+90.*cam1-204.*cam2+114.*cam3,540.-86.*cam1+156.*cam2-70.*cam3),
                    angle=3.1*cam1-6.15*cam2+3.05*cam3,
                    zoom=1.+.222*(cam1-cam3))
        if self.look>=2:
            reach=ease(t,1.48,2.38,1.53)-ease(t,3.396,4.207,1.53)
            swing=1.-ramp(t,2.28,3.58)
            pan=(960.+reach*(swing*316.-141.),540.+reach*(213.-430.*swing))
            view=camera(pan=pan,angle=reach*(-4.5+10.2*swing),zoom=1.+reach*(.61+.62*swing))
        if getattr(self,"counter_style",self.look)>=3:
            wide=ease(t,1.51,2.407,1.68)
            settle=ramp(t,2.44,2.977)
            down=ramp(t,2.617,3.407)
            end=ease(t,3.381,4.225,1.55)
            x=960.-111.*wide-41.*settle+203.*down-51.*end
            # Stay above the first bullet until the instant it sounds.
            y=540.-176.*wide+42.*settle+278.*ramp(t,2.869,3.412)-144.*end
            zoom=1.+1.86*wide-.506*settle-.48*down-.874*end
            angle=2.54*wide-3.1*settle-3.93*down+4.49*end
            view=camera(pan=(x,y),zoom=zoom,angle=angle)
        self.prepare(t,view=view)
        # Match the original note on the first frame. The supporting words
        # begin to pale as they gather into the three full stops.
        copy_ink=g.tint(0x23262a,CONTROL,ramp(t,.0,.213))
        for i,parts in enumerate(GROUPS):
            anchor=self.detail(i,*self.origin(i))[0]
            for j,(row,part) in enumerate(parts):
                q=g.step(t,PERIOD[i]-.145+.075*j,PERIOD[i]+.765+.058*j)
                if q>=1.:continue
                self.filler(row,part,mode=1,col=copy_ink,stop=anchor,sweep=(q,0.),arc=-426.+144.*j,shade=(.08+.43*i,0.))
        for i in range(3):
            point,r,glow,weight=self.point(t,i)
            v=pulse(t-LAND[i],-.45,.26)
            d=t-LAND[i]
            enter=ease(d,-.984,-.51,1.97)
            leave=ease(d,-.349,-.009,1.97)
            # Punctuation travels through ink, so it only appears on clear
            # paper as a complete stop, a counter or a bullet.
            # The B has a large space to its left. Transfer to the stem before
            # exposure 1783 so even a shutter sample in that space stays blank.
            through=(ramp(enter,.031,.198)*(1.-ramp(enter,.802,.961))
                    +ramp(leave,.006,[.144,.083,.045][i])*(1.-ramp(leave,.817,.968)))
            travel=getattr(self,'through',1.)*through
            self.stamp(point,r,glow,.08+.43*i,opacity=1.-travel)
            self.title(i,*self.position(t,i),mode=2,sweep=(weight*(1.-v*.97),travel),stop=point,shade=(.08+.43*i,0.))
        return self.finish()
    def frame(self,t):return self.resolve(t)
if __name__=='__main__':
    opt=args()
    check(Resolve(opt.width,opt.look),opt)

