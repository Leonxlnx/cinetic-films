"""The rule carries each of the nine fields from a concert surface to a text field."""
from instrument import *
from scipy.interpolate import PchipInterpolator
import acts,weave,gemini as g,gate
from timing import BREAK,TYPE,PRESS,RANK,ORDER_IN,ANSWER,EXPORT,OPEN,TRANSIT
BG=0x0B0D13
def planar(s,t,jitter,draw,travel=None):
    if travel is not None and s.temporal>.0:
        return gate.project(s,t,jitter,draw,travel)
    s.start(t,jitter);s.grain=.0
    if 'desk' not in s.bank:
        p,c=sheet(n=s.w/1920.)
        image=s.texture(pixels(p),mip=False)
        s.bank['desk']=p,c,image
    page,c,tex=s.bank['desk']
    c.save();c.translate(960.+1920.*s.jitter[0],540.+1080.*s.jitter[1]);draw(c,t);c.restore()
    tex.write(pixels(page).tobytes())
    s.screen(s.color,'ui.glsl',dict(canvas=tex))
def table_stack(s,t,jitter):
    fold=sat((t-BREAK)/1.023)
    white=lambda x:step(TYPE-.652,TYPE-.026,x)
    dt=.5*s.temporal
    if ('act',1) not in s.bank:s.bank[('act',1)]=s.texture(acts.plate(1,2. if s.fine else 1.))
    weave.expose(s,min(-.1,t-TYPE),jitter,mode=1,fold=fold,white=white(t),under=s.bank[('act',1)],
                 limits=(white(t-dt),white(t+dt)))
def rank(s,t,jitter):
    white=lambda x:1.-step(RANK,RANK+.581,x)+step(ANSWER-.519,ANSWER-.021,x)
    dt=.5*s.temporal
    weave.expose(s,t-ORDER_IN,jitter,mode=2,white=white(t),limits=(white(t-dt),white(t+dt)))
@cache
def prompt_cam():
    keys=a([
        [TYPE,528.,154.,3.41],
        [11.487,581.,160.,3.556],
        [12.678,599.,222.,3.761],
        [13.207,407.,136.,3.048],
        [13.615,-18.,49.,2.317],
        [13.912,-216.,14.,2.621],
        [14.08,-601.,-67.,3.761],
        [14.315,-1841.,-377.,6.829],
        [14.589,-2929.,-639.,9.419],
        [14.683,-3089.,-681.,9.781],
        [14.721,-2810.,-606.,9.038],
        [14.774,-1005.,-221.,5.166],
        [14.848,-211.,-57.,3.615],
        [14.943,-82.,-83.,3.229],
        [15.074,8.,-73.,3.022],
        [15.178,6.,-79.,2.98],
        [15.418,-39.,-99.,2.532],
        [RANK,-76.,-118.,2.186]])
    # Interpolate the actual Send position in image space. A free camera
    # spline drifts a few pixels away from the contact on a fast push.
    keys[:,1:3]+=keys[:,3:4]*a([[334.,74.]])
    spline=PchipInterpolator(keys[:,0],keys[:,1:],axis=0)
    def camera(t):
        x,y,z=spline(t)
        return a([x-334.*z,y-74.*z,z])
    return camera
@cache
def answer_cam():
    keys=a([
        [ANSWER,.0,46.,2.228],
        [20.911,48.,91.,2.547],
        [22.17,64.,75.,2.656],
        [22.622,69.,34.,2.491],
        [23.314,847.,-309.,4.142],
        [23.714,1488.,-548.,6.214],
        [EXPORT,1632.,-644.,6.684],
        [24.63,1379.,-661.,5.71],
        [25.048,422.,-704.,4.061],
        [25.759,369.,-796.,4.216],
        [OPEN,168.,-861.,4.571],
        [TRANSIT,-31.,-1035.,5.611]])
    return PchipInterpolator(keys[:,0],keys[:,1:],axis=0)
def origin(j,k):
    return [(-656.,114.,529),(-2.,117.,549),(648.,117.,532)][k],304.*(j-1)
def field(c,j,k,text,x,y,size,weight,shade,track,progress,tail=0.):
    (sx,sz,sw),sy=origin(j,k)
    o=progress
    # A field recedes once, maintaining the identity and the time of its act.
    x=mix(sx,x,o)
    y=mix(sy,y,o)-38.*math.sin(PI*o)*(.6+.17*k)
    h=mix(sz,size,o)
    w=round(mix(sw,weight,o)/5)*5 if .0001<o<.9999 else sw if o<.0001 else weight
    label(c,text,x,y,h,w,tint(0xE3E3E3,shade,o),track=mix((-.022,-.034,-.028)[k],track,o),
          align=.5,o=1.-tail)
def query(c,t):
    x,y,z=prompt_cam()(float(np.clip(t,TYPE,RANK))).tolist()
    coming=step(TYPE+.028,TYPE+.538,t)
    answered=gate.sent(t)
    leaving=ee(PRESS+.539,RANK,t)
    c.clear(color(tint(BG,g.BACK,coming*(1.-leaving))))
    click=math.exp(-((t-PRESS)*37.)**2)
    hover=step(14.249,14.423,t)
    question=step(TYPE+.596,TYPE+.823,t)
    departing=step(PRESS+.461,PRESS+.687,t)
    if coming>.0:
        c.save();c.translate(x,y);c.scale(z,z)
        layer(c,coming)
        symbols=1.-step(PRESS+.144,PRESS+.228,t)
        heading=1.-step(PRESS-.35,PRESS-.134,t)
        if heading>.0:
            blit(c,emblem('gemini'),-345.,-192.,31.,o=heading)
            appearance=step(TYPE+.431,TYPE+.713,t)
            label(c,'What should we do today?',-344.,-144.,32.,438,g.LIGHT,o=appearance*heading)
        # One panel contracts onto its own copy. Nothing vanishes between
        # the release and the sent question.
        left=mix(-366.,-69.,answered)
        right=mix(366.,232.,answered)
        rr(c,left,mix(-110.,-103.,answered),right-left,mix(220.,157.,answered),
           mix(30.,25.,answered),tint(g.PANEL,0x29354A,answered),1.-departing)
        if symbols>.0:
            layer(c,symbols)
            g.prompt(c,[],click,False,hover,False,answered)
            c.restore()
        position=mix(-339.,-47.,answered)
        label(c,g.PROMPT,position,-78.,19.,430,g.LIGHT,track=.003,o=question*(1.-departing))
        caret=11.424<t<13.193 and math.cos(t*9.72)>.0
        if caret:
            end=-339.+measure(g.source_line(ORDER[-1]),19.,430,.003)
            rr(c,end+1.,4.,1.42,22.,.68,g.LIGHT)
        if answered>.0:
            blit(c,emblem('gemini'),-302.,89.,34.,o=answered*(1.-leaving))
        c.restore();c.restore()
    for j,i in enumerate(ORDER):
        row=ROWS[i]
        position=mix(-339.,-47.,answered)
        for k,text in enumerate(row):
            h=19.
            w=measure(text,h,430,.003)
            tx=x+(position+.5*w)*z;ty=y+(-47.+j*31.)*z
            position+=w+measure('   ',h,430,.003)
            start=TYPE+.054*j+.053*k
            p=ee(start,start+.753,t)*(1.-leaving)
            field(c,j,k,text,tx,ty,h*z,430,g.LIGHT,.003,p)
    if t>13.33 and t<14.974:
        u=ee(13.411,14.555,t)
        xx=x+z*(188.+151.*u-134.*answered);yy=y+z*(137.-58.*u-56.*answered)
        g.pointer(c,xx,yy,.772*z*(1.-.097*click),-5.,step(13.381,13.763,t)*(1.-step(PRESS+.088,PRESS+.204,t)))
def response(c,t):
    x,y,z=answer_cam()(float(np.clip(t,ANSWER,TRANSIT))).tolist()
    reveal=step(ANSWER+.547,ANSWER+.932,t)
    c.clear(color(tint(BG,g.BACK,reveal)))
    hover=step(24.042,24.196,t)*(1.-step(25.551,25.665,t))
    click=math.exp(-((t-EXPORT)*26.)**2)
    if reveal>.0:
        c.save();c.translate(x,y);c.scale(z,z)
        layer(c,reveal)
        strokes=[ee(ANSWER+.581+.058*i,ANSWER+.949+.058*i,t) for i in range(4)]
        g.result(c,visible=4.*step(ANSWER+.543,ANSWER+1.101,t),over=hover,click=click,withText=False,extents=strokes)
        for k,txt in enumerate(FIELDS):
            label(c,txt,g.HEADER[k],g.TOP,g.REPLY_SIZE,563,g.LIGHT,track=.003,o=step(ANSWER+.511+k*.073,ANSWER+.798+k*.073,t))
        c.restore();c.restore()
    for j,row in enumerate(ROWS):
        for k,text in enumerate(row):
            w=measure(text,g.REPLY_SIZE,g.REPLY_WEIGHT,.003)
            start=ANSWER+.053*j+.031*k
            q=ee(start,start+.812,t)
            field(c,j,k,text,x+(g.HEADER[k]+.5*w)*z,y+(g.TOP+(j+1)*55.)*z,g.REPLY_SIZE*z,g.REPLY_WEIGHT,0xDADCE0,.003,q)
    done=step(25.257,25.427,t)
    if t>EXPORT:
        slide=ee(EXPORT+.052,EXPORT+.467,t)
        c.save();c.translate(x,y);c.scale(z,z);c.translate(.0,24.*(1.-slide))
        layer(c,slide)
        rr(c,-317.,164.,391.,56.,9.,0x080808,.32,blur=4.)
        rr(c,-317.,162.,391.,56.,9.,0xE9E9EA)
        c.save();c.clipRect(rect(-303.,177.,231.,26.))
        label(c,'Creating spreadsheet',-295.,190.-24.*done,16.3,461,0x1B1B1B,track=.003,o=1.-done)
        label(c,'New spreadsheet created',-295.,190.+24.*(1.-done),16.3,461,0x1B1B1B,track=.003,o=done)
        c.restore()
        if t<25.337:
            c.drawArc(rect(28.,179.,21.,21.),t*431.,243.,False,paint(0x0B57D0,1.-step(25.257,25.337,t),2.4))
        rr(c,-68.,170.,124.,40.,18.,0xC2D9FD,step(25.931,26.112,t)*.79)
        label(c,'Open Sheets',-6.,190.,15.4,594,0x0B57D0,track=.001,o=step(25.328,25.427,t),align=.5)
        c.restore();c.restore()
    u=ee(22.307,24.243,t)
    move=ee(25.287,26.341,t)
    hit=math.exp(-((t-OPEN)*31.)**2)
    below=28.*math.exp(-((t-23.792)/.318)**2)
    g.pointer(c,x+z*(84.-289.*u+217.*move),y+z*(146.-31.*u+81.*move+19.*math.sin(PI*move)+below),.793*z*(1.-.108*(click+hit)),-4.,step(22.289,22.706,t)*(1.-step(TRANSIT+.013,TRANSIT+.182,t)))
def expose(s,t,jitter=(.0,.0)):
    if t<BREAK:acts.programme(s,t,jitter)
    elif t<TYPE:table_stack(s,t,jitter)
    elif t<RANK:
        path=None
        if 13.781<t<14.534 or 14.677<t<14.991:
            path=lambda u:gate.question(prompt_cam(),u)
        planar(s,t,jitter,query,path)
    elif t<ANSWER:rank(s,t,jitter)
    else:
        path=None
        if 22.716<t<23.816 or 24.483<t<25.049:
            path=lambda u:gate.table(answer_cam(),u)
        planar(s,t,jitter,response,path)

