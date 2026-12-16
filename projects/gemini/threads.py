"""One bar of a letter to four strings to twelve cells.

The camera follows the crossbar of the first e in Open Sheets. Three
four-ply horizontal bands thread through the future columns of the sheet.
All world, texture and product coordinates are tied here so the lettering
never cuts to a different position in the middle of a move.
"""
from instrument import *
from timing import OPEN,TRANSIT,ARRIVAL
from interface import planar,response,answer_cam
from weave import rotation
from scipy.interpolate import PchipInterpolator
import sheet as grid
import gemini as g
import lettering as letters

DIVE=27.192
HEAD=(-421.,-235.)
RADIUS=92.
OFF=-520.
END=460.
YP=227.
XP=598.
FIRST=-122.
XC=(-XP,.0,XP)
YC=(FIRST,FIRST+YP,FIRST+2.*YP)
HEIGHT=213.
WIDTH=584.
ORIGIN=(-897.,YC[2]+16.,.0)
RELEASE=(27.678,28.058,28.443)
FLAT=29.984
FILL=30.366

@cache
def fall():
    keys=a([
        [TRANSIT,5.611],
        [26.689,6.972],
        [26.843,14.116],
        [26.946,39.492],
        [27.063,164.57],
        [27.143,536.12],
        [DIVE,908.]])
    return PchipInterpolator(keys[:,0],np.log(keys[:,1]))
@cache
def bar():
    text='Open Sheets'
    glyph,em,width=shape(text,UI,594,.001)
    y=190.-(glyph.computeTightBounds().centerY()+271.5)/em*15.4
    x=-6.-.5*width*15.4+measure('Open Sh',15.4,594,.001)+15.4*(.276+.001)
    return x,y
def click_path(t):
    ox,oy,oz=answer_cam()(TRANSIT).tolist()
    bx,by=bar()
    z=math.exp(float(fall()(np.clip(t,TRANSIT,DIVE))))
    p=ee(TRANSIT,26.975,t)
    x=mix(ox+oz*bx,.0,p);y=mix(oy+oz*by,.0,p)
    return x,y,z,.0
def click(c,t):
    # The first short section keeps the real notification live. Once it
    # covers the image, draw only the interior of its active control.
    ox,oy,oz=answer_cam()(TRANSIT).tolist()
    bx,by=bar()
    x,y,z,_=click_path(t)
    c.save();c.translate(x,y)
    if z<34.:
        c.scale(z/oz,z/oz);c.translate(-ox-oz*bx,-oy-oz*by)
        response(c,t)
    else:
        c.clear(color(0xE9E9EA))
        c.scale(z,z);c.translate(-bx,-by)
        rr(c,-68.,170.,124.,40.,18.,0xC2D9FD,.79)
        label(c,'Open Sheets',-6.,190.,15.4,594,0x0B57D0,track=.001,align=.5)
    c.restore()
@cache
def lens():
    # Optical push to an oblique half-turn over the four strands. The last
    # beat looks squarely at the chart so the columns arrive in register.
    keys=a([
        [DIVE,*ORIGIN[:2],227.,21147.,0.,0.,0.],
        [27.309,-907.,342.,339.,6763.,5.,-6.,-5.3],
        [27.503,-883.,331.,692.,3436.,19.,-21.,-26.1],
        [27.792,-642.,257.,1077.,2596.,34.4,-12.,-46.3],
        [28.169,-341.,99.,1384.,2166.,39.1,13.,-33.8],
        [28.582,-21.,-16.,1688.,1822.,26.7,22.,-18.2],
        [28.976,106.,-86.,2117.,1916.,11.,12.,-7.3],
        [29.381,41.,-36.,2066.,1911.,3.,5.2,-1.7],
        [29.898,0.,0.,1809.,1809.,0.,0.,0.],
        [FLAT,0.,0.,1801.,1801.,0.,0.,0.]])
    return PchipInterpolator(keys[:,0],keys[:,1:],axis=0)

@cache
def types():
    # Fitted concert titles keep their recognisable weights and counters.
    # This same drawing is used by the printed bands and flat sheet.
    return [
        [(334.,89.,CLOCK_WEIGHT,CELL,100,CLOCK_TRACK,.0),(438.,113.,798,ANTON,100,.001,-.034),(315.,93.,767,WIDE,107,ROOM_TRACKS[0],-.028)],
        [(332.,89.,CLOCK_WEIGHT,CELL,100,CLOCK_TRACK,.0),(451.,89.,798,WIDE,103,-.032,.0),(253.,91.,767,WIDE,107,ROOM_TRACKS[1],.0)],
        [(335.,89.,CLOCK_WEIGHT,CELL,100,CLOCK_TRACK,.0),(420.,107.,800,ANTON,100,.017,-.079),(251.,91.,767,WIDE,108,ROOM_TRACKS[2],-.041)]]
PAPER=0xE1ECFF
INK=0x121D36
BLUE=0x0B57D0
HEAD_INK=0x244890
BODY=(0xFFD049,0x06331D,0x0C48FB)
FACE=(0x161328,0xC9FF91,0xFFFAE3)
SEAM=0x0F162C

def words(c,i,k,x,y,fitted=1.,w=None,h=None,ink=W):
    caption=ROWS[i][k]
    tw,th,weight,family,width,track,slant=types()[i][k]
    block(c,caption,x,y,tw*fitted if w is None else w,th*fitted if h is None else h,
          ink,weight,family,width,track,slant=slant)
@cache
def header():
    return (143.,124.,900,WIDE,115,-.04,.0)
def cap(c,k,x,y,fitted=1.,ink=W):
    tw,th,weight,family,width,track,slant=header()
    block(c,chr(65+k),x,y,tw*fitted,th*fitted,ink,weight,family,width,track)
def plates(fine):
    n=2. if fine else 1.
    p,c=sheet(1920.,1080.,n)
    c.translate(960.,540.)
    for k,x in enumerate(XC):
        cap(c,k,x,(HEAD[0]+HEAD[1])*.5)
        for i,y in enumerate(YC):words(c,i,k,x,y)
    return alpha(p)

def mesh(s):
    if 'warp' in s.bank:return s.bank['warp']
    # Four closed curved surfaces per band. The arcs can flatten into
    # ribbons independently before finally meeting at the cell borders.
    ctx=s.ctx
    n=592 if s.fine else 401
    h=28 if s.fine else 20
    t,q,k=np.meshgrid(np.linspace(0.,1.,n+1,dtype='f4'),np.linspace(-PI,PI,h+1,dtype='f4'),np.arange(4,dtype='f4'),indexing='ij')
    pos=np.stack((t,np.sin(q),np.cos(q),k),-1)
    ids=np.arange(pos.size//4,dtype='i4').reshape(pos.shape[:-1])
    indices=np.stack((ids[:-1,:-1],ids[1:,:-1],ids[:-1,1:],ids[:-1,1:],ids[1:,:-1],ids[1:,1:]),-1)
    vbo=ctx.buffer(pos.tobytes());ibo=ctx.buffer(indices.tobytes())
    p=s.program('cloth.glsl','#version 430\n'+LIB.split('float aa(')[0]+glsource('cloth.vert'))
    vao=ctx.vertex_array(p,[(vbo,'4f','curve')],ibo)
    plate=s.texture(plates(s.fine))
    s.bank['warp']=p,vao,plate
    return p,vao,plate
def expose(s,t,jitter=(0.,0.),variant=1):
    if t<DIVE:return planar(s,t,jitter,click,click_path)
    if t>=FLAT:return planar(s,t,jitter,register)
    s.start(t,jitter);s.grain=.487*step(DIVE,DIVE+.181,t)*(1.-step(FLAT-.43,FLAT-.021,t))
    p,draw,letters=mesh(s)
    s.color.clear(.0588,.0863,.1726,1.)
    s.color.use()
    s.ctx.disable(gl.CULL_FACE|gl.BLEND);s.ctx.enable(gl.DEPTH_TEST)
    x,y,d,focal,rx,ry,rz=lens()(float(np.clip(t,DIVE,FLAT))).tolist()
    if variant==2:rx*=.31;ry*=.276;rz*=.174
    configure(p,**s.camera(),turning=rotation(rx,ry,rz),glass=(x,y,d,focal),variant=variant,
              across=(XP,YP,FIRST),interval=(OFF,END),body=(WIDTH,HEIGHT),starts=RELEASE,
              head=HEAD,rise=RADIUS,origin=DIVE)
    s.use(p,dict(letters=letters))
    for k in range(6):
        configure(p,thread=k)
        draw.render(gl.TRIANGLES)
    s.ctx.disable(gl.DEPTH_TEST)
def desktop(c,tx,ty,z,glow):
    # The final spreadsheet is already in place under the four printing
    # rules. The header cells and their letters need only be drawn once.
    c.clear(color(tint(SEAM,grid.MENU,glow)))
    if glow<.0001:return
    c.save();layer(c,glow)
    c.scale(z,z);c.translate(-tx,-ty)
    grid.title(c);grid.formula(c,False)
    grid.grid(c,.0,body=False,headings=False)
    c.restore();c.restore()
def field(i,k,tx,ty,z):
    x=XC[k]
    if i<0:
        text=chr(65+k)
        initial=header()
        final=(UI,507 if not k else 441,100,-.014)
        u=(.5*(grid.COL[k]+grid.COL[k+1])-tx)*z;v=(133.-ty)*z
        dst=letters.registration(text,u,v,z*12.,final[1],final[3],final[0],.5)
        top=123.;bottom=grid.ROW
        lo,hi=HEAD
        bg,fg,key=PAPER,HEAD_INK,(0x174EA6 if not k else grid.GREY)
    else:
        text=ROWS[i][k]
        initial=types()[i][k]
        final=(CELL,grid.CELL_WEIGHT,100,.0)
        u=(grid.COL[k+1]-5.4-tx if k==0 else grid.COL[k]+5.1-tx)*z
        v=(grid.ROW+grid.PITCH*(i+1.5)-ty+.51)*z
        dst=letters.registration(text,u,v,z*grid.CELL_SIZE,grid.CELL_WEIGHT,.0,CELL,1. if k==0 else .0)
        top=grid.ROW+grid.PITCH*(i+1);bottom=top+grid.PITCH
        lo=YC[i]-.5*HEIGHT;hi=YC[i]+.5*HEIGHT
        bg,fg,key=BODY[i],FACE[i],grid.TEXT
    w,h,weight,family,width,track,slant=initial
    source=(family,weight,width,track)
    src=(x,(lo+hi)*.5,w,h)
    start=(x-WIDTH*.5,lo,x+WIDTH*.5,hi)
    end=((grid.COL[k]-tx+.5)*z,(top-ty+.5)*z,(grid.COL[k+1]-tx+.5)*z,(bottom-ty+.5)*z)
    return (text,source,final,src,dst,slant,start,end,bg,fg,key)
def register(c,t):
    tx,ty,z=grid.pose(t)
    glow=step(30.534,31.114,t)
    if t>31.281:return grid.setup(c,t)
    desktop(c,tx,ty,z,glow)
    # A two percent spring on the last string relaxes as the cells travel.
    pulse=.0173*(step(FLAT,30.189,t)-step(30.228,30.602,t))
    c.save();c.scale(1.+pulse,1.+pulse)
    for k in range(3):
        for i in range(-1,3):
            text,source,family,src,dst,slant,start,end,bg,fg,key=field(i,k,tx,ty,z)
            delay=.052*k+.048*(i+1)
            u=ee(30.171+delay,30.982+delay,t)
            advance=ee(30.292+delay,30.986+delay,t)
            box=[mix(a,b,u) for a,b in zip(start,end)]
            x,y,r,b=box
            pos=[mix(a,b,advance) for a,b in zip(src,dst)]
            top=(y+b)*.5
            pos[1]=mix(top,pos[1],.817)
            pos[1]+=advance*.183*(dst[1]-.5*(end[1]+end[3]))
            weight=step(30.273+delay,30.987+delay,t)
            reveal=step(30.74+delay,30.947+delay,t)
            cut=mix(x-61.,r+61.,reveal)
            def lettering(color):
                letters.ink_at(c,text,source,family,pos,weight,color,lean=slant*(1.-weight))
            if cut<r:
                c.save()
                c.clipRect(rect(cut,y-.31,r-cut+.31,b-y+.62))
                rr(c,x,y,r-x,b-y,.0,bg)
                if .001<reveal<.999:
                    for j in range(4):rr(c,cut+j*9.31,y,3.8,b-y,.0,fg,.627)
                lettering(fg)
                c.restore()
            if cut>x:
                c.save();c.clipRect(rect(x-.31,y-.31,cut-x+.31,b-y+.62));lettering(key);c.restore()
    c.restore()

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='warp')
    parser.add_argument('--variant',type=int,default=1)
    args=parser.parse_args()
    base=time.monotonic();s=Stage(args.width)
    for t in args.times or [DIVE,27.313,27.638,27.92,28.26,28.67,28.91,29.24,29.57,29.96,30.2]:
        guard.budget(D);s.frame();expose(s,t,variant=args.variant);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
    print(len(args.times),round(time.monotonic()-base,2),flush=True)
