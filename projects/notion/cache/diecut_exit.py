"""One last trick. A perforated hour ticket gives up its illustrated stub."""
from theatre import *

def brass(c):
    disk(c,57,57,48,0xF5D080)
    disk(c,57,57,43,0xE2B854,stroke=2)
    disk(c,57,57,21,0x725229)
    disk(c,57,58,14,0x453A24)
    nib(c,'M 56 60 Q 66 8 81 53 M 56 60 Q 69 84 80 67',6,PERSIMMON,.18)
def tab_art(c):
    rush(c,1)
    xf(c,710,123,.48,0.)
    c.translate(-57,-57)
    brass(c)
    c.restore()
def red_line(s,b,a,d):
    # The loose end of a red cord draws a line just below 'both'.
    # It runs through a tiny brass eyelet in the ticket.
    tension=ramp(b,71.96,73.43)
    pull=ease(b,74.66,75.07)
    q=1.-iso(71,ramp(b,71.68,72.96))[:,None]
    p=mix(a,d,q)
    p[:,1]-=(44.+.13*abs(d[1]-a[1]))*np.sin(np.pi*q[:,0])
    p[:,1]+=19.*np.sin(q[:,0]*8.+b*4.)*np.sin(np.pi*q[:,0])*(1.-tension)
    p[:,2]+=19.*np.sin(q[:,0]*np.pi)
    s.line(p,7.15,PERSIMMON)

def print_point(q,u,v):
    """Lift a mark on the print into its triangle on the bent strip."""
    x=u*(q.shape[1]-1)
    y=v*(q.shape[0]-1)
    i,j=int(x),int(y)
    x,y=x-i,y-j
    if x+y<=1.:
        return (1.-x-y)*q[j,i]+x*q[j,i+1]+y*q[j+1,i]
    return (x+y-1.)*q[j+1,i+1]+(1.-x)*q[j+1,i]+(1.-y)*q[j,i+1]

@lru_cache(None)
def cut_edge():
    # One shared, asymmetric tear along the pressed seam.
    noise=np.random.RandomState(8197)
    strands=noise.normal(0.,.44,123)
    strands[::5]+=noise.uniform(-1.08,1.08,25)
    return strands.astype('f4')

def ticket(s,b):
    # The cut runs through the actual perforation at x 234.
    art=s.plate('closing-ticket',770,243,tab_art,scale=2.14)
    run=ease(b,72.64,74.91,1.43)
    rebound=46.*pulse(b,74.96,.29)-8*pulse(b,75.37,.3)
    turn=ease(b,75.12,76.72,1.85)
    snap=ease(b,74.92,75.84,1.83)
    rise=ease(b,74.04,76.41,1.77)
    tear=ease(b,74.8,75.37,1.61)
    edge=cut_edge()*ramp(b,74.77,74.93)
    angle=4.7*cos(b*5.)*(1.-rise)-14*sin(pi*turn)+6.5*pulse(b,76.67,.164)
    dx=mix(-1760.,0.,run)+rebound
    dy=232.-311.*rise-68.*sin(pi*rise)-36.*pulse(b,74.28,.47)
    dz=29.+223.*sin(pi*turn)-29.*turn
    s0=mix(.78,1.,ramp(b,73.78,75.13))
    with s.group(dx,dy,dz,s0,rx=-8*(1.-turn)-27.*sin(pi*turn),ry=180.*turn,rz=angle):
        if turn<.5:
            # One printed square on a short stack of paper.
            uv=grid_uv(1,122).copy()
            X=234.*uv[:,:,0]-117.
            X[:,1]+=edge
            p=np.stack((X,243.*uv[:,:,1]-121.5,np.zeros_like(X)),axis=-1)
            uv[:,:,0]=(X+117.)/770.
            for i,c in enumerate((0xD49321,0xF7C958,0xFFCE55)):
                s.mesh(p-v(0.,0.,7.5-2.5*i),art,color=c,uv=uv,cast=(i==0))
            s.mesh(p,art,uv=uv,cast=False)
        else:
            with s.group(ry=-180.):
                logo=s.plate('brand',300,300,lambda c:brand(c,150,150,284),scale=3.)
                s.card(logo,w=248.,lit=.07)
    if snap>=1.:return v(2100.,132.,16.)
    base_angle=4.7*cos(b*5.)*(1.-rise)
    with s.group(dx+1340.*snap,dy+128.*snap,dz*(1.-tear),s0,
                 rx=-8*(1.-tear),rz=base_angle+9.*snap):
        uv=grid_uv(22,122).copy()
        uv[:,0,0]=edge/536.
        X=117.+536.*uv[:,:,0]
        Y=-121.5+243.*uv[:,:,1]
        free=sin(pi*tear)
        Z=free*69.*np.sin(pi*uv[:,:,0])*(.62+uv[:,:,1]*.72)
        X+=free*uv[:,:,1]**2*53.
        uv[:,:,0]=(234.+536.*uv[:,:,0])/770.
        uv[:,0,0]=(234.+edge)/770.
        q=np.stack((X,Y,Z),axis=-1)
        s.mesh(q,art,uv=uv)
        eyelet=print_point(q,(710.-234.)/536.,123./243.)
        return s.point(*(eyelet+v(0.,0.,1.4)))
def last_run(s,b):
    t=(b-69.)*4./7.
    u=step(b,69.37,74.51)
    x=mix(-1177.,1236.,u)+79.*sin(pi*2*u)
    phase=(x+1126.)/326.+.08
    bark=pulse(b,73.09,.24)
    s1=.486+.034*bark
    y=257.
    marks={}
    tip=run(s,t,x,y,18.,s1,angle=-4.-7.*bark,phase=phase,floor=316.-41*bark,
            lock=1.,gaze=-6.*bark,carry=b<72.88,markers=marks,travel=326./s1)
    return marks['pennant']
def signoff(s,b):
    t=(b-69.)*4./7.
    swap=ramp(b,73.32,76.78)
    lift=ease(b,73.55,75.18,1.67)
    s.cam(0,0,0,span=1980.-109.*(1.-exp(-t/3.47)),focus=0.,aperture=.24,
          sun=(.31-.09*swap,.44-.1*swap))
    s.card(None,0,0,-66.,3840,2160,color=tint(PULP,0xFFFEF9,swap))
    if lift<1.:
        with s.group(0.,-786.*lift,0.,rx=-21.*sin(pi*lift)):
            ink_title(s,b-69,'Time for both.',0,-104.,0.,192.,align=.5,tracking=-.021,lag=.057)
    # The far end leaves the frame first. Pass off its pull over time so
    # there's no snap on the section of thread still visible in the gate.
    d=v(1253.+1107.*step(b,74.54,75.84),93.,20.)
    if b<75.14:d=mix(last_run(s,b),d,ramp(b,74.38,75.14))
    if b>71.68:
        a=ticket(s,b)
        if b<75.84:red_line(s,b,a,d)
    landing=arrival(b,76.97,78.55,2.4)
    if landing>0.:
        label(s,'Notion Calendar',0.,159.+64*(1-landing),0.,100,'Strong',0x090909,-.041,opac=landing,mode=.08)

def proof():
    s=Press(352)
    rows=[]
    for group in [(70.,71.,71.97,72.49,73.06),(73.34,73.71,74.13,74.56,74.81),
                  (75.02,75.25,75.53,75.83,76.04),(76.22,76.71,77.04,78.41,81.97)]:
        row=[]
        for b in group:
            guard.budget(HERE);s.start()
            signoff(s,b);s.expose()
            frame=s.read()[:,:,::-1].copy()
            row.append(cv.copyMakeBorder(frame,3,3,3,3,cv.BORDER_CONSTANT,value=(32,32,32)))
        rows.append(np.hstack(row))
    s.release()
    cv.imwrite(str(HERE/'prev'/'ticket-trial.jpg'),np.vstack(rows),[cv.IMWRITE_JPEG_QUALITY,94])
if __name__=='__main__':proof()

