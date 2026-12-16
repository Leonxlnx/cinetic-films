"""Analytical mark locations for motion and mix. Does not create frames."""
from gate import *
from dataclasses import dataclass
from types import SimpleNamespace
import mobile,film,again,live,entry,select_ui,comments
import statistics
@dataclass
class Spot:
    f:int
    x:float
    y:float
    size:float
    alpha:float=1.
    asset:str='pointer'
    press:float=.0
    @property
    def clear(self):
        z=self.size
        width=.71*z
        reach=.896*z
        if self.asset in ('caret','touch','grip'):width=reach=.5*z
        return min(self.x-.13*z,1920.-self.x-width,self.y-.105*z,1080.-self.y-reach)
    def distance(self,p):
        return hypot(p.x-self.x,p.y-self.y)
@dataclass
class Rig:
    press:Letterpress
    f:int=0
    route:Spot|None=None
    def pointer(self,x,y,size,hand=False,press=.0,alpha=1.):
        self.route=Spot(self.f,x,y,size*(1.-.139*press),alpha,press=press)
def paths(offx=again.FOCUS_START[0],offy=again.FOCUS_START[1]):
    rig=Rig(Letterpress())
    start,_=title_target(rig)
    def position(f):
        if 0<=f<69:
            x,y,z,p,a,h=showpage(None,f).cursor
            return Spot(f,x,y,z,a)
        if 231<=f<260:
            u=ease(f,206.,246.,2.14)
            cam=lenslock(start,FULL,u,TX,TY,-141.,34.)
            hot=coast(f,227.,260.)
            x,y=arc(point(cam,369.,124.),point(cam,1042.,224.),hot,.0,-43.)
            return Spot(f,x,y,59.,smooth(f,231.,248.))
        if 260<=f<394:
            a=drift(f)
            hot,u,depth=control(a,f)
            x,y,s=hot
            size=mix(59.,127.,u)*(1.-.083*depth)
            where=arc(point(a,1042.,224.),(x+19.*s,y+19.*s),coast(f,260.,293.),91.,62.)
            pin=arc(where,(x-32.*s,y+3.45*s),snap(f,284.,323.),-23.,11.)
            glide=ease(f,332.,390.,2.12)
            x,y=arc(pin,point(select_state(f).cam,*TOUCH),glide,-73.,-107.)
            return Spot(f,x,y,mix(size,91.,glide),press=punch(f,394.,5.,8.))
        if 394<=f<423:
            x,y,z,p,a,h=note_state(f).cursor
            return Spot(f,x,y,z,a,press=p)
        if 603<=f<649:
            if f<635:
                x,y=arc(comments.SUBMIT_START,(1015.,612.),coast(f,603.,632.),-159.,73.)
                a=smooth(f,603.,609.)
            else:
                p=coast(f,635.,648.)
                x,y=1015.+159.*p,612.+70.*p
                a=1.-p
            return Spot(f,x,y,141.,a,press=punch(f,635.,5.,9.))
        if 1012<=f<1040:
            x,y=site_cursor(LEAVE,(.246,.39))
            t=coast(f,1012.,1040.)
            return Spot(f,x+43.*(1.-t),y+17.*(1.-t),83.,smooth(f,1019.,1036.))
        if 1040<=f<1183:
            if f<1091:x,y=site_cursor(view_at(f,0),exit_tip(f))
            else:x,y=site_cursor(FOCUS,(-1.41,.03))
            return Spot(f,*live.seek(f,x,y))
        if 1183<=f<1385:
            x,y=site_cursor(view_at(f,0),sweep(f))
            return Spot(f,x,y,mix(76.,98.,sin(pi*ramp(f,1183.,1385.))))
        if 1385<=f<1436:
            target,bubble=request_cameras(rig)
            cam=lenslock(view_at(f,0),target,ease(f,1414.,1459.,2.46),172.,766.,53.,38.)
            x,y=arc(site_cursor(cam,sweep(f)),point(cam,156.,766.),coast(f,1385.,1418.),61.,103.)
            return Spot(f,x,y,76. if f<1414 else 58.,1.-smooth(f,1422.,1436.),'pointer'if f<1414 else 'caret',punch(f,1420.,5.,8.))
        if 1603<=f<=1809:
            cam,split,*_=mobile_camera(f)
            first=point(FULL,253.,STATUSY+68.)
            if f<1638:
                x,y=arc(point(FULL,350.,628.),first,coast(f,1602.,1636.),-38.,11.)
            else:x,y=arc(first,point(cam,split,526.),coast(f,1638.,1683.),18.,-25.)
            a=smooth(f,1603.,1616.)*(1.-smooth(f,1677.,1684.))
            b=active(f,1684.,1789.,6.,20.)
            if a>b:return Spot(f,x,y,65.,a,press=punch(f,1636.,4.,8.))
            return Spot(f,x,y,69.,b,'grip',punch(f,1694.,5.,12.))
        if 1921<=f<=1948 or 2193<=f<=2223:
            hit=T1 if f<2000 else T2
            cx,cy,w,z,r,top,wide=position_touch(f)
            u,v=contact_position(hit)
            lens=lens_state(cx+r*u,cy+r*v,f,hit)
            return Spot(f,lens[0],lens[1],lens[2]*2.,lens[3],'touch',indent(f,hit))
        if 2286<=f<=2454:
            t=local_frame(f)
            cam,*_=ask_look(rig,max(2356.,t))
            x,y=point(cam,231.,791.)
            end=(x+offx,y+offy)
            if t<=2356.:
                X,Y=arc((1769.,837.),end,coast(f,2286.,2356.+HOLD_RESULT),-66.,-47.)
                return Spot(f,X,Y,88.,smooth(f,2286.,2303.))
            mx,my=point(cam,147.2,766.)
            X,Y=follow_input(end,(mx-27.,my+6.),coast(t,2359.,2416.))
            return Spot(f,X,Y,88.,1.-smooth(t,2426.,2437.),'caret'if beam_change(t)>=.5 else 'pointer',punch(t,TAPIN,3.,6.))
    out=[position(k) for k in range(2700)]
    return {p.f:p for p in out if p is not None and p.alpha>.001}
def report(d):
    out=[]
    for f,p in d.items():
        speed=p.distance(d[f-1])if f-1 in d else .0
        accel=.0
        if f-1 in d and f+1 in d:
            a,b=d[f-1],d[f+1]
            accel=hypot(a.x+b.x-2.*p.x,a.y+b.y-2.*p.y)
        out.append({**vars(p),'speed':speed,'accel':accel,'clear':p.clear})
    return out
def summarize(o):
    for a,b in [(0,69),(229,423),(600,650),(1000,1183),(1183,1436),(1603,1815),(1900,2224),(2285,2457)]:
        points=[p for p in o if a<=p['f']<b and p['alpha']>.47]
        if not points:continue
        row={}
        for k in ['speed','accel','clear']:
            func=min if k=='clear'else max
            z=func(points,key=lambda p:p[k])
            row[k]=(z['f'],round(z[k],1))
        print(a,row)
if __name__=='__main__':
    d=paths()
    o=report(d)
    summarize(o)
    save(SEE/'pointer-paths.json',o)
