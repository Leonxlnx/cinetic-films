"""A spoken word passing from a vibrating surface into a flat ink impression.

The surface is displaced by two traveling acoustic modes. The derivatives
of its bevel and each traveling phase give a local normal for the key and
return lights. Raised or flat, the word is clipped to the original lettering.
"""
from studio import *
from voice import say,ORANGE,AZURE
from duet import FELT,edition,CW,CH
from journal import COLD
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)

WORD=say('Blue',468.,560,-.033)
WIDTH=WORD.w
HEIGHT=WORD.h
UP=0x5DD7FE
DOWN=0x075EB1
RGB=np.float32
BYTE=np.uint8
STRETCH=1.
PX=3.0
BRIGHT_PALETTE=(0x001074,0x0428B9,0x0644F2,0x177DFA,0x31C4FF,0x89E2FF,0xCEFBFF,0xF9FFFF)
LIGHT_PALETTE=(0x042266,0x0751B8,0x077CC5,0x13A7EB,0x67D6FF,0xA7E9FF,0xCBF7FF,0xF0FFFF)
RIGHT=1230.
LEFT=1260.

def clamp(a):
    return np.clip(a,0.,1.)
def cubic01(a):
    a=clamp(a)
    return a*a*(3.-a*2.)
def blend8(a,b,x):
    return BYTE(clamp((a.astype(RGB)*(1.-x)+b.astype(RGB)*x)/255.)*255.+.49)

@lru_cache(maxsize=4)
def colormap(colors):
    u=np.linspace(0,len(colors)-1,769)
    x=np.arange(len(colors))
    c=np.array([rgb(i) for i in colors])
    return np.stack([np.interp(u,x,cols) for cols in c.T],axis=-1).round().astype(BYTE)
def grade(tone,swatches):
    lut=colormap(swatches)
    sample=np.int32(clamp(tone)*(len(lut)-1)+.5)
    return lut[sample]

@lru_cache(maxsize=1)
def art_array():
    s,c=page(CW,CH,2.,None)
    edition(c,1)
    return np.asarray(s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType))[:,:,:3].copy()

class Grid:
    def __init__(self,precision):
        self.pixel=precision
        w=ceil((WIDTH+PX*2)*precision);h=ceil((HEIGHT+PX*2)*precision)
        self.w=w;self.h=h
        self.cx=.5*w/precision
        self.cy=.5*h/precision
        self.X=(np.arange(w,dtype=RGB)[None,:]+.5-w/2)/precision
        self.Y=(np.arange(h,dtype=RGB)[:,None]+.5-h/2)/precision
        count=2 if precision>=.86 else 3
        surface=sk.Surface(w*count,h*count)
        c=surface.getCanvas()
        c.clear(sk.ColorBLACK)
        c.scale(precision*count,precision*count)
        WORD.draw(c,self.cx,self.cy,WHITE)
        plate=np.asarray(surface.makeImageSnapshot())[:,:,0].copy()
        p=BYTE(plate>=128)
        depth=cv2.distanceTransform(p,cv2.DIST_L2,5)-cv2.distanceTransform(1-p,cv2.DIST_L2,5)
        depth*=1./(count*precision)
        self.depth=cv2.resize(depth,(w,h),interpolation=cv2.INTER_AREA)
        self.active=np.where(self.depth>-2.25/precision)
        self.u=self.X[0,self.active[1]]
        self.v=self.Y[self.active[0],0]
        self.el=self.depth[self.active]
        self.a=.5-self.u/WIDTH
        # A soft normal for the cast top, a shorter one for the engraved edge.
        top=cv2.GaussianBlur(self.depth,(0,0),4.8*precision)
        rim=cv2.GaussianBlur(self.depth,(0,0),1.03*precision)
        def normal(values):
            dx=cv2.Sobel(values,cv2.CV_32F,1,0,ksize=3,scale=precision*.125)
            dy=cv2.Sobel(values,cv2.CV_32F,0,1,ksize=3,scale=precision*.125)
            return dx[self.active],dy[self.active]
        dx,dy=normal(top)
        vx,vy=normal(rim)
        f=clamp(self.el/22.)
        bevel=(1-f)**.86
        key=cubic01(1.-self.el/6.6)
        self.edge=key
        self.sx=-.63*bevel*dx-.67*key*vx
        self.sy=-.63*bevel*dy-.67*key*vy
        self.p0=(self.u*.057+.131*self.v+.18*np.sin(self.u*.07))
        # Phase and gradient of a spiral of shallow ribs in the print surface.
        self.curve=self.u+.00153*self.v*self.v+15.*np.sin(self.v*.015)
        self.ax=1.
        self.ay=.00306*self.v+.225*np.cos(self.v*.015)
        self.shine=.23+.19*np.sin(self.u*.021+self.v*.007)
        self.phase=self.curve*(tau/83.)
        self.rib=cubic01((self.el+1.6)/10)
        self.outline=cubic01(1.-self.el*1.63)
        self.region=np.broadcast_to(self.X,(h,w))
        self.stock=np.zeros((h,w,4),BYTE)
        self.edgefield=np.minimum(WIDTH*.5-np.abs(self.X),HEIGHT*.5-np.abs(self.Y))
        self.cutoff=RGB(-self.depth.min()+2.1)
        spec=np.exp(-np.square(np.remainder(self.el*.239,1.)-.25)*17.)*.116
        self.fine=spec*clamp((20.-self.el)/14.)
        self.focus=np.exp(-((self.u-68.)/191.)**2-((self.v-52.)/167.)**2)
    def impulse(self,t):
        # The blue editor speaks first. The warmer voice answers after half a second.
        r=(self.a-(t-RIGHT)/35.)*5.31
        l=(1.-self.a-(t-LEFT)/36.)*5.9
        return np.exp(-r*r),np.exp(-l*l)
    def selected(self,t,ax,ay,key,wave,gate):
        # The original spiral lies across the u and e. The light crests
        # run from one editor to the other without moving the outlines.
        sx=300.+self.u*.566+5.23*ax+31.*wave
        sy=495.+self.v*.523+6.6*ay+8.*gate
        mx=(sx*2.)[:,None];my=(sy*2.)[:,None]
        mx=np.resize(mx,(-(-len(mx)//125),125))
        my=np.resize(my,mx.shape)
        pix=cv2.remap(art_array(),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        pix=pix.reshape(-1,3)[:len(sx)].astype(RGB)
        center=.53+.32*np.cos(self.phase*.83+wave+.029*t)
        alt=grade(.159+.41*key+.341*center+.18*self.fine,BRIGHT_PALETTE)
        pct=.51+.19*self.focus-.19*gate
        mix=pct[:,None]
        tint=np.asarray([.67,.88,1.],RGB)
        bright=.137+.10*clamp(key)+.17*gate+.18*self.outline+self.fine
        col=alt*(1.-mix)+pix*mix+tint[None,:]*bright[:,None]*255.
        return BYTE(np.clip(col,0.,255.))
    def relief(self,t,variant=0):
        right,left=self.impulse(t)
        gate=np.minimum(1.,right+left)
        wave=.52*right-.43*left
        arg=self.phase+.35*np.sin(self.v*.023+.027*t)+.07*(t-1300.)+2.67*wave
        # The sharp and soft return travel as one surface.
        section=np.sin(arg)+.46*np.sin(2.*arg+.34)+.17*np.sin(3.*arg+.08)
        power=.23+.71*gate+.094*np.sin((self.u*.011)+.041*t)
        mod=section*power*self.rib
        ax=self.sx+mod
        ay=self.sy+mod*self.ay
        v=1./np.sqrt(1.+ax*ax+ay*ay)
        key=(-.62*ax-.42*ay+.66)*v
        if variant==12:return self.selected(t,ax,ay,key,wave,gate)
        fill=(.46*ax-.34*ay+.83)*v
        wire=(.64*ax+.74*ay+.21)*v
        bloom=clamp(key)**10
        cool=clamp(fill)**14
        rim=clamp(wire)**9
        if variant==0:
            level=.36+.33*key+.15*fill-.07*self.edge-.09*np.sin(arg)
            level+=.21*bloom+.18*cool+.17*rim+.25*self.outline
            level+=.072*np.sin(.016*self.v+.02*t)+.035*np.cos(.017*self.u)
            return grade(level,BRIGHT_PALETTE)
        if variant==1:
            teeth=(.5+.5*np.cos(arg+.26))**4.47
            brass=(.5+.5*np.sin(arg))**10
            body=.53+.19*section+.054*np.sin(self.u*.008-.014*t)
            val=(body-.01*teeth+.17*brass)*(.68+.32*self.rib)
            val+=.14*bloom+.13*cool+.17*key+.29*self.outline
            return grade(val,BRIGHT_PALETTE)
        if variant>=6:
            # The cover's curved folds stay visible inside the ink.
            sx=300.+self.u*.567+23.*ax+68.*wave
            sy=493.+self.v*.596+19.*ay+14.*gate
            if variant==7:
                sx=295.+self.u*.478+10.*ax
                sy=523.+self.v*.55+11.*ay+41.*wave
            if variant in (12,13):
                # The center of the printed spiral sits directly over the u.
                # A pressure wave bends its raised ribs without shearing them off.
                sx=300.+self.u*.566+5.23*ax+31.*wave
                sy=495.+self.v*.523+6.6*ay+8.*gate
                if variant==13:
                    sx=303.+self.u*.596+11.7*ax+48.*wave
                    sy=499.+self.v*.687+9.*ay+14.*gate
            art=art_array()
            mx=(sx*2.)[:,None];my=(sy*2.)[:,None]
            mx=np.resize(mx,(-(-len(mx)//125),125))
            my=np.resize(my,mx.shape)
            pix=cv2.remap(art,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            pix=pix.reshape(-1,3)[:len(sx)].astype(RGB)
            keylight=.103+.15*key+.07*cool+.07*rim
            if variant>=8:
                lk=np.hypot(self.u-98.,self.v-59.)
                phase=.071*lk+.32*np.sin(self.phase*.49)+2.71*wave+.022*t
                fringe=clamp(.65+.37*np.sin(phase))**3
                keylight=.13+.067*key+.45*fringe+.068*bloom
            tint=np.asarray([.67,.88,1.],RGB)
            spec=np.exp(-np.square(np.remainder(self.el*.239,1.)-.25)*17.)*.116
            line=spec*clamp((20.-self.el)/14.)
            if variant>=9:
                energy=.34+.29*key+.11*fill+.22*fringe+.17*gate
                base=grade(energy,BRIGHT_PALETTE)
                mix=.69 if variant==9 else .58
                col=pix*mix+base*(1.-mix)+tint[None,:]*(keylight*.68+line+.22*self.outline)[:,None]*255.
                if variant in (11,12,13):
                    center=.53+.32*np.cos(self.phase*.83+wave+.029*t)
                    pw=.159+.41*key+.341*center+.18*line
                    alt=grade(pw,BRIGHT_PALETTE)
                    col=alt*.65+pix*.35+tint[None,:]*(.16+.2*gate+.17*self.outline+line)[:,None]*255.
                    if variant in (12,13):
                        focus=np.exp(-((self.u-68.)/191.)**2-((self.v-52.)/167.)**2)
                        pct=.51+.19*focus-.19*gate
                        if variant==13:pct=.42+.14*focus+.17*(1.-ease(t,1236.,1280.))
                        mix=pct[:,None]
                        bright=.137+.10*clamp(key)+.17*gate+.18*self.outline+line
                        col=alt*(1.-mix)+pix*mix+tint[None,:]*bright[:,None]*255.
            else:
                col=pix*.83+tint[None,:]*(keylight+line+.19*self.outline)[:,None]*255.
            return BYTE(np.clip(col,0.,255.))
        if variant>=3:
            delta=self.curve + (.49 if variant==4 else .06)*self.v
            flow=.52*np.sin(.016*self.v+.006*self.u+.062*t)
            phase=delta*(tau/(98 if variant==3 else 122.))+1.52*wave+flow
            phase+=.044*(t-1300.)*clamp(.24+gate)
            p=np.remainder(phase/tau+.71,1.)
            m=cubic01(p*5.)*cubic01((1.-p)*6.8)
            lip=np.exp(-np.square((p-.114)*18.5))
            lip2=np.exp(-np.square((p-.167)*60.))
            ridge=.72-.57*(1-np.exp(-2.*p))+.19*(1.-cubic01(p*1.71))
            tone=.25+.17*key+.065*cool+.123*bloom
            k=(.38+.51*self.rib)
            energy=(.06+.06*gate)+ridge+.19*lip+.094*lip2
            val=(1.-k)*tone+k*energy+.23*self.outline
            if variant==4:
                val=.22+.12*key+.38*self.rib+.35*rim+.26*self.outline
                val+=.36*lip+.16*lip2-.26*(.67+.27*gate)*m
            if variant==5:
                # The pulse turns at the contour. The ink follows the silhouette.
                lines=self.el+.88*np.sin(self.phase)*gate
                ink=np.exp(-np.square((np.remainder(lines,4.)-1.6)*1.13))
                front=.51+.29*np.cos(phase)+.16*np.sin(phase*1.51-.82)
                val=.181+.34*key+.47*front+.24*rim
                val+=.18*ink*cubic01((19.-self.el)/16.)+.2*self.outline
            return grade(val,BRIGHT_PALETTE)
        # Softer, satin ink. Cross-screened light follows the response.
        tone=.29+.35*key+.16*bloom+.11*fill+.15*cool+.33*self.outline
        screen=np.sin(self.p0*5.+.14*mod)*np.sin(.79*self.u-.26*self.v)
        tone+=.08*np.sin(self.phase*.38+.04*t)+.031*screen
        return grade(tone,LIGHT_PALETTE)
    def surface(self,t,variant=0,reveal=1.):
        arr=self.stock.copy()
        arr[:,:,3]=255
        word=self.relief(t,variant)
        arr[self.active[0],self.active[1],:3]=word
        return arr

@lru_cache(maxsize=3)
def grid(precision=1.):return Grid(precision)

def precision(c):
    z=abs(c.getTotalMatrix().getScaleX())
    return .55 if z<.62 else 1.12
def texture(c,state,rgba):
    img=sk.Image.fromarray(rgba,colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType,copy=True)
    dst=sk.Rect.MakeXYWH(-state.cx,-state.cy,2*state.cx,2*state.cy)
    c.drawImageRect(img,dst,sk.SamplingOptions(sk.FilterMode.kLinear))
def print_word(c,t,variant=0,detail=None):
    state=grid(precision(c) if detail is None else detail)
    rgba=state.surface(t,variant)
    with save(c):
        c.clipPath(WORD.at(),doAntiAlias=True)
        texture(c,state,rgba)

def study(index=0):
    scale=.515
    w=WIDTH+160;h=HEIGHT+135
    s,c=page(2*w,3*h,scale,FELT)
    print('ink',WIDTH,HEIGHT)
    for j in range(3):
        for i,t in enumerate((1246.,1313.)):
            with save(c,w*(.5+i),h*(.5+j)):
                print_word(c,t,j+3*index)
    export(s,D/'cache'/f'membrane-{chr(65+index)}.png')
if __name__=='__main__':study(int(sys.argv[1]) if len(sys.argv)>1 else 0)
