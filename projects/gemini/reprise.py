"""One selected data row opens back onto the act, time and stage."""
from instrument import *
from scipy.interpolate import PchipInterpolator,CubicHermiteSpline
from interface import planar
from timing import CHOOSE,REPRISE,FLIP
import sheet as grid
import threads as loom
import lettering as letters

INK=0x101324
RED=0xFF4715
GOLD=0xFFD967
FIR=0x083623
LIME=0xD4FF92
ROYAL=0x123CF7
ICE=0xFFFBE4

@cache
def framing():
    tx,ty,z=grid.pose(REPRISE)
    base=[(grid.ROW+grid.PITCH*i-ty)*z for i in range(1,5)]
    keys=a([
        [REPRISE,*base],
        [36.033,-77.,71.,181.,293.],
        [36.147,-157.,125.,246.,378.],
        [36.356,-413.,249.,476.,692.],
        [36.57,-591.,341.,602.,852.],
        [36.81,-569.,147.,439.,698.],
        [37.099,-540.,-164.,207.,554.],
        [FLIP,-540.,-180.,180.,540.]])
    # Continue the selected row's position and speed out of the sheet.
    # The next five frames compress before the upper edge springs open.
    curve=PchipInterpolator(keys[:,0],keys[:,1:],axis=0)
    speed=curve.derivative()(keys[:,0])
    _,vy,vz=grid.camera().derivative()(REPRISE)
    speed[0]=[vz*(grid.ROW+grid.PITCH*i-ty)-z*vy for i in range(1,5)]
    return CubicHermiteSpline(keys[:,0],keys[:,1:],speed,axis=0)

@cache
def wave_pattern():
    p=sk.Path()
    for x in range(-1540,1541,12):
        y=33.*math.sin(.0101*x)+27.*math.cos(.0068*x)+8.7*math.sin(.014*x)
        if x==-1540:p.moveTo(x,y)
        else:p.lineTo(x,y)
    return p
def stock(c,t,i,height,power):
    if i==0:
        rr(c,-998.,-height*.5,1996.,height+.1,.0,GOLD)
        c.save();c.translate(92.,-23.-77.*power)
        for k in range(27):
            angle=TAU*k/27.+(t-36.34)*.172
            b=angle+.112
            p=sk.Path();p.moveTo(.0,.0)
            p.lineTo(1740.*math.cos(angle),1740.*math.sin(angle))
            p.lineTo(1740.*math.cos(b),1740.*math.sin(b))
            p.close();c.drawPath(p,paint(RED))
        c.restore()
    elif i==1:
        rr(c,-998.,-height*.5,1996.,height+.1,.0,FIR)
        wave=wave_pattern()
        for k in range(-22,23):
            y=k*13.4
            c.save();c.translate(116.*(t-36.45)+8.1*k,y)
            c.drawPath(wave,paint(0x61ED9D,.428,2.4));c.restore()
    else:
        rr(c,-998.,-height*.5,1996.,height+.1,.0,ROYAL)
        for k in range(8):
            c.save();c.translate(-k*13.-(t-36.9)*24.,k*23.+6.2)
            loom.words(c,2,1,.0,.0,w=874.,h=221.,ink=0x5084FF)
            c.restore()
            c.save();c.translate(-k*13.-(t-36.9)*24.,k*23.-.42)
            loom.words(c,2,1,.0,.0,w=874.,h=221.,ink=ROYAL)
            c.restore()

def blank(c,i,x0,center,h,divider,enlarge):
    # The selected row numbers and the formula bar remain real until the
    # poster color reaches their edges.
    solid=grid.PANEL if i==0 else W
    rr(c,-988.,-h*.5,1976.,h,.0,solid)
    rr(c,-1090.,-h*.5,1090.+x0,h,.0,grid.BLUE if not i else grid.HEAD)
    gap=23.*enlarge
    label(c,str(i+2),x0-gap,.0,12.*enlarge,445,W if not i else grid.GREY,align=.5)
    for d in divider:rr(c,d,-h*.5,4.6,h,.0,grid.HAIR)
    rr(c,x0-.7,-h*.5,6.43,h,.0,grid.RULER)
    rr(c,-988.,-h*.5,1976.,4.61,.0,grid.HAIR)
    if not i:
        rr(c,x0,-h*.5,2187.,h,.0,grid.BLUE,1.,1.76*enlarge)
    elif i==1:
        rr(c,x0,-h*.5,2187.,4.73,.0,grid.BLUE)
def measures(i,k,power):
    if k==1:
        return (.0,mix((853.,876.,874.)[i],1021.,power),
                   mix((249.,184.,221.)[i],456.,power))
    if k==0:return (-731.,mix(334.,299.,power),mix(112.,129.,power))
    return (731.,mix((304.,258.,249.)[i],287.,power),mix((109.,108.,114.)[i],123.,power))
def reprise(c,t):
    if t<REPRISE+.004:return grid.setup(c,t)
    tx,ty,z=grid.pose(t)
    c.clear(color(grid.MENU))
    y=framing()(min(FLIP,t)).tolist()
    if y[0]>-540.5 or y[-1]<540.5:
        c.save();c.scale(z,z);c.translate(-tx,-ty)
        grid.title(c);grid.formula(c,True)
        grid.grid(c,1.,body=False,first=True)
        c.restore()
    if y[-1]<540.5:
        # Keep the rows beneath LOOP FOX attached to its bottom rule.
        # A fixed underlay would briefly reveal a second row number 4.
        c.save();c.clipRect(rect(-990.,y[-1],1980.,541.-y[-1]))
        c.translate(.0,y[-1]);c.scale(z,z);c.translate(-tx,-grid.ROW-4.*grid.PITCH)
        grid.grid(c,.0,body=False,selection=False)
        c.restore()
    left=(grid.COL[0]-tx)*z
    cols=[(px-tx)*z for px in grid.COL[1:4]]
    for i in range(3):
        h=y[i+1]-y[i];center=(y[i+1]+y[i])*.5
        power=ee(36.041,36.552,t)*(1.-ee(36.627,37.181,t)) if not i else .0
        lead=35.947+.067*i
        arrival=ee(lead,lead+.467,t)
        gate=mix(-1043.,1034.,arrival)
        c.save();c.translate(.0,center)
        c.clipRect(rect(-990.,-h*.5,1980.,h+.37))
        if arrival<.999:
            blank(c,i,left,center,h,cols,z)
        if arrival>.0:
            c.save();c.clipRect(rect(-1002.,-h*.5,max(.0,1002.+gate),h+.37))
            stock(c,t,i,h,power)
            c.restore()
        bounds=[]
        for k in range(3):
            text,source,family,src,dst,slant,_,_,_,_,_=loom.field(i,k,tx,ty,z)
            shift=.019*k+.068*i
            q=ee(REPRISE+.013+shift,36.534+shift,t)
            endx,endw,endh=measures(i,k,power)
            x=mix(dst[0],endx,q)
            yoff=(1.-q)*.51*z+(power*26. if k!=1 else .0)
            w=mix(dst[2],endw,q);height=min(h*.746,mix(dst[3],endh,q))
            pos=(x,yoff,w,height)
            fg=(INK,LIME,ICE)[i]
            reveal=step(36.112+.081*i,36.627+.081*i,t)
            italic=slant*q
            half=(w+abs(italic)*height)*.5
            bounds.append((x-half-11.1*float(i==2 and k==1),x+half,yoff))
            def text_ink(tone):
                if q>.99999:
                    loom.words(c,i,k,x,yoff,w=w,h=height,ink=tone)
                else:
                    letters.ink_at(c,text,source,family,pos,1.-q,tone,lean=italic)
            if gate<x+w*.5+20.:
                text_ink(grid.TEXT)
            if gate>x-w*.5-20.:
                c.save()
                c.clipRect(rect(-990.,-h*.5,max(.0,990.+gate),h+.37))
                if i==0 and k!=1:
                    rw=(w+61.)*ee(36.014,36.271,t)
                    rr(c,x-rw*.5,yoff-height*.5-14.,rw,height+28.,.0,GOLD)
                if i==2 and k==1 and reveal>.04:
                    c.save();c.translate(-11.1,13.4);text_ink(INK);c.restore()
                text_ink(fg)
                c.restore()
        # Keep the four rules between the actual moving words. At first
        # the two gaps are almost closed. Let each one open in its own time.
        if reveal>.001:
            for j in (0,1):
                lo,hi=bounds[j][1],bounds[j+1][0]
                width=min(mix(64.,21.,power),max(.0,hi-lo-39.))*reveal
                if width<.25:continue
                ideal=(-1. if j==0 else 1.)*mix(501.,550.,power)
                edge=19.5+width*.5
                mid=max(lo+edge,min(hi-edge,ideal))
                yoff=bounds[2*j][2]
                for r in range(4):
                    rr(c,mid-width*.5,yoff+(r-1.5)*15.-2.,width,4.,.0,fg,reveal)
        if arrival>.001 and arrival<.999:
            for j in range(4):
                rr(c,gate-29.+j*7.9,-h*.5,3.8,h,.0,INK,.89)
        weight=step(36.037,36.453,t)
        if i and weight>.0:rr(c,-990.,-h*.5,1980.,6.,.0,INK,weight)
        c.restore()

def expose(s,t,jitter=(0.,0.)):
    planar(s,t,jitter,reprise)
if __name__=='__main__':
    times=(REPRISE,36.061,36.157,36.278,36.508,36.817,37.04,FLIP)
    result=Image.new('RGB',(800,len(times)//2*228),0)
    base=time.monotonic()
    for j,t in enumerate(times):
        p,c=sheet(1920.,1080.,400./1920.)
        c.translate(960.,540.);reprise(c,t)
        result.paste(Image.fromarray(pixels(p)),(400*(j%2),228*(j//2)))
    result.save(D/'cache/reprise.png')
    print(round(time.monotonic()-base,2))
