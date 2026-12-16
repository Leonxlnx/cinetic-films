"""Compare moving notches, a common axle and the final shutter rhythm."""
from ribbonB import *
def material(t,mode=0,w=352,sample=0.,view=0):
    # The visible input is the full width of the camera gate. w is the
    # inspection width. Evaluate in projected paper units.
    h=w*9//16
    py,px=(np.mgrid[:h,:w].astype('f')+.5)*(1920./w)
    qx=px-960.;qy=py-540.
    c,z,a,p,k,r,fan=generation(t+sample,view!=0)
    if view:
        broad=scope(t)
    else:
        broad=0.
    x=qx*cos(a)+qy*sin(a)
    y=qy*cos(a)-qx*sin(a)
    depth=1.+p*x/960.
    yy=y*(1.+1.06*broad)/(depth*z)
    u=(x/(depth*z)+c-LEFT)/SPAN
    a=np.clip(u,0,1)
    bend=a*a*(3.-2.*a)
    aa=(1920./w)*.84/(z*depth)
    channels=np.zeros((3,h,w),'f')
    stars=np.zeros_like(u)
    front=mix(.53,1.,ease(t,27.81,29.21))
    fade=S(.0,.09,a)*S(1.,.81,a)*S(front,front-.05,a)
    radius=r*fade
    for j in range(3):
        h=119.*(j-1)
        slope=h*6*a*(1-a)/SPAN
        d=(yy-h*bend)/(1.+slope*slope)**.5
        wave=(u-.13)*12.7-k*.49+j*.461
        gap=119.*bend/(1.+(.63*slope)**2)**.5
        gauge=np.minimum((.81+.41*gap)/(1.+radius*(6.78+fan*10.15)),1.)
        strain=radius*gauge
        height=.78+strain*(3.52+fan*5.61)*(.08+.92*(np.cos(wave)**2+.046)**.5)
        for layer in range(2):
            col=(j+layer)%3
            sign=(2.*layer-1.)
            yy0=sign*strain*(2.+fan*4.6)*np.sin(wave)
            plane=d-yy0
            dist=abs(plane)-height
            normal=np.clip(plane/height,-1,1)
            angle=sign*np.cos(wave)
            edge=S(aa,-aa,abs(dist)-.112)
            texture=.804+.186*angle+.051*normal
            hit=np.maximum(0.,angle)*np.exp(-abs(dist)*1.8)
            glow=.156*np.exp(-abs(dist)*1.06)
            surface=S(aa,-aa,dist)
            grain=surface*texture+edge*.25+hit*.33+glow*.63
            if mode==0:
                pitch=48.
                l=np.mod((u+.014*normal*np.sin(wave))*pitch,1.)
                d0=(abs(l-.5)-.452)*SPAN/pitch
                th=np.maximum(d0,dist)
                detail=np.maximum(dist,d0)+np.clip(.29+np.minimum(d0,dist),0,.29)*.65
                # Match proxy mask precision even on the phone board.
                m=S(.32,.68,strain)*S(.45,.17,1.68/(z*depth))
                dist=mix(dist,detail,m)
                hit=np.maximum(0.,angle)*np.exp(-abs(dist)*1.8)
                glow=.156*np.exp(-abs(dist)*1.06)
                surface=S(aa,-aa,dist)
                edge=S(aa,-aa,abs(dist)-.112)
                grain=surface*texture+edge*.25+hit*.33+glow*.63
            else:
                pitch=(48.,38.,38.,31.)[mode]
                shaft=np.clip(d/(height+abs(yy0)),-1.,1.)
                if mode==1:shaft=normal
                offset=.012*shaft*np.sin(wave)
                l=np.mod((u+offset)*pitch,1.)
                period=SPAN/pitch
                w=period*z*depth
                notch=.429-.031*S(55.,20.,w)
                d0=(abs(l-.5)-notch)*period
                bulge=np.minimum(.89,np.minimum(.64*height,period*.17))
                u0=d0+bulge;v0=dist+bulge
                straight=np.minimum(0.,np.maximum(u0,v0))
                bevel=straight+np.hypot(np.maximum(u0,0.),np.maximum(v0,0.))-bulge
                detail=S(.11,.47,strain)*S(16.,32.,w)
                body=S(aa,-aa,bevel)
                rim=S(aa,-aa,abs(bevel)-.071)
                light=np.exp(-abs(bevel)*3.3)
                softRim=body*texture+rim*.11+light*(.066+.122*np.maximum(0.,angle))
                grain=mix(grain,softRim,detail)
                edge=mix(edge,rim,detail)
            levels=np.clip(grain,0.,1.)*S(-.014,.011,u)*S(front,front-.03,u)
            channels[col]=np.maximum(channels[col],levels)
            stars+=edge*.045*radius*angle
    image=screen(channels)+stars[:,:,None]
    if view>1:
        for i,col in enumerate((4,5,6)):
            hit=29.813+.139*i
            on=soft(t,hit-.261,hit+.031)*soft(t,30.615,30.261)
            surge=exp(-((t-hit)/.149)**2)
            x=(u-1.)*SPAN-3.*on
            y=yy-119.*(i-1.)
            w,h=5.96*on*(1.+.26*surge),20.42*on*(1.+.19*surge)
            R=4.8*on
            vx=np.abs(x)-w+R;vy=np.abs(y)-h+R
            d=np.hypot(np.maximum(vx,0.),np.maximum(vy,0.))+np.minimum(0.,np.maximum(vx,vy))-R
            cap=S(aa,-aa,d)
            glow=np.exp(-np.abs(d)*.237)*(.169+.172*surge)
            image+=COLORS[col]*(glow*on)[:,:,None]
            image=mix(image,COLORS[col]+.028+.083*surge,(cap*on)[:,:,None])
    return np.uint8(np.clip(image*255.,0.,255.))[:,:,::-1]
if __name__=='__main__':
    rows=[]
    for b in (28.337,28.614,28.94,29.22,29.411):
        rows.append(np.hstack([material(b,k,336) for k in (0,1,2,3)]))
    cv.imwrite(str(F/'silkC.png'),np.vstack(rows),[cv.IMWRITE_PNG_COMPRESSION,1])
