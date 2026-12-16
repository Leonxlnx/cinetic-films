"""Notes and Writing Tools, traced against the macOS 26 user guide.
Coordinates are in the screenshot's design units, not output pixels.
"""
from paragraph import *
import io
W,H=518.,420.
FONT=30.
X=34.
Y=121.
LH=1.36*FONT
BODY_CENTER=np.array([X+FONT*M*.5,Y+LH*3.])
BULLET_X=73.
BULLET_Y=121.
POP_W,POP_H=197.,268.
POP_X,POP_Y=35.,Y-134.
HOVER_X,HOVER_Y=17.,Y
MENU_CLICK=10.5
KEY_CLICK=15.
BUTTON_X,BUTTON_Y=POP_X+49.,POP_Y+184.5
INK=0x343436
def begin(w,h,k):
    s=sk.Surface(round(w*k),round(h*k))
    c=s.getCanvas();c.clear(0);c.scale(k,k)
    return s,c
def pixels(s):
    return s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
def art(file):
    raw=Path(file).read_bytes()
    return sk.Image.MakeFromEncoded(raw)
def item(c,im,x,y,w,h=None):
    if h is None:h=im.height()*w/im.width()
    c.drawImageRect(im,g.rect(x-w*.5,y-h*.5,w,h),sk.SamplingOptions(sk.FilterMode.kLinear),g.paint(g.W))
def ui(c,label,x,y,z,k='Text',i=INK,align=0.,tracking=-.011):
    g.txt(c,label,x,y,z,i,k,tracking,align,base=.315)
def label(c,text,x,y,i=INK):
    ui(c,text,x,y,10.06,'Text',i)
def shape(c,a,b,width,color=INK):
    g.line(c,*a,*b,width,color)
def markup(c,x,y,scale=1.,i=INK):
    g.xf(c,x,y,scale)
    g.line(c,-4.75,4.76,2.44,-2.36,1.42,i)
    g.path(c,[(-4.75,3.8),(-5.4,5.5),(-3.79,4.82)],i=i,closed=True)
    g.line(c,4.03,-4.10,4.39,-4.55,1.52,i)
    c.restore()
def sheet(c,x,y,r,n=2,m=2,i=INK):
    g.xf(c,x,y,r)
    g.rr(c,-4.,-3.32,8.,6.64,.67,i,stroke=.73)
    for k in range(1,n):g.line(c,-4.,-3.32+k*6.64/n,4.,-3.32+k*6.64/n,.64,i)
    for k in range(1,m):g.line(c,-4.+k*8./m,-3.32,-4.+k*8./m,3.32,.64,i)
    c.restore()
def inside(c,x,y,active=False):
    col=0x565659 if not active else g.W
    g.rr(c,x-6.,y-6.46,12.,12.92,1.5,0xe9e9eb if not active else 0x699efb)
    for k in range(3):
        dy=y-2.61+2.61*k
        g.disk(c,x-3.47,dy,.55,col)
        g.rr(c,x-1.98,dy-.653,6.1,1.306,.368,col)
def roster(c,x,y):
    # Three outlined, monochrome tools follow the guide.
    g.disk(c,x,y,5.32,INK,stroke=.91)
    for dx in [-1.6,1.6]:g.rr(c,x+dx-.4,y-1.96,.81,1.71,.42,INK)
    g.path(c,[(x-2.23,y+1.12),(x,y+3.99,x+2.23,y+1.12)],.89,INK)
    y+=18.56
    g.rr(c,x-5.53,y-2.63,11.06,6.98,1.31,INK,stroke=.89)
    g.path(c,[(x-2.44,y-2.72),(x-2.39,y-4.77,x,y-4.77),(x+2.28,y-4.77,x+2.44,y-2.72)],.86,INK)
    g.path(c,[(x-5.27,y-.57),(x,y+1.81,x+5.27,y-.57)],.93,INK)
    g.rr(c,x-.62,y-.34,1.24,1.94,.37,INK)
    y+=18.59
    for s in [-1.,1.]:
        g.line(c,x-5.26,y+s*1.65,x+5.26,y+s*1.65,1.05,INK)
        g.path(c,[(x-1.44,y+s*5.72),(x+1.44,y+s*5.72),(x,y+s*3.01)],i=INK,closed=True)
def panel():
    k=10
    s,c=begin(POP_W,POP_H,k)
    # Clear base receives the live panel tint and keyboard focus glow in the shader.
    for q in [12.5,102.8]:
        g.rr(c,q,39.4,81.97,39.23,9.21,0xe8e8ea)
    ui(c,'Describe your change',34.8,22.0,9.77,'Text',0x3c474f)
    # First-party mark from the official hover button, preserving its original shape.
    source=Image.open(A/'guide262.png').convert('RGBA')
    raw=np.array(source).astype(float)
    white=raw[:,:,:3].min(axis=2)*raw[:,:,3]/255.
    ic=np.zeros((44,47,4),dtype='uint8')
    y,x=np.mgrid[0:44,0:47]
    ic[:,:,:3]=np.stack((242.+.16*x,142.-y,81.+y*2.35),axis=2).astype('uint8')
    ic[:,:,3]=np.uint8(white[8:52,9:56])
    im=sk.Image.fromarray(ic,colorType=sk.ColorType.kRGBA_8888_ColorType)
    item(c,im,24.84,22.0,12.33)
    for j in [87.14,151.61,238.4]:g.rr(c,15.19,j,166.,.545,.28,0xcacacd)
    for word,x in [('Proofread',53.38),('Rewrite',144.04)]:ui(c,word,x,67.59,10.06,align=.5)
    g.disk(c,52.24,51.25,4.45,INK,stroke=.98)
    g.line(c,55.55,54.55,58.51,57.55,1.25,INK)
    for j,d in enumerate([2.85,2.85,2.10]):g.line(c,50.89,50.18+j*1.06,50.89+d,50.18+j*1.06,.53,INK)
    x,y=143.69,52.77
    c.drawArc(g.rect(x-5.45,y-5.45,10.90,10.90),-53.,323.,False,g.paint(INK,stroke=.91))
    g.line(c,x-2.02,y+2.16,x+2.57,y-2.51,.85,INK)
    g.path(c,[(x-1.,y-7.03),(x-1.,y-3.76),(x+1.76,y-5.45)],i=INK,closed=True)
    roster(c,22.95,100.91)
    for n,word in enumerate(['Friendly','Professional','Concise']):label(c,word,34.65,100.91+18.56*n)
    for n,word in enumerate(['Summary','Key Points','List','Table']):
        y=165.2+n*19.56
        x=22.94
        if n!=1:g.rr(c,x-6.,y-6.46,12.,12.92,1.50,0xe9e9eb)
        label(c,word,34.65,y)
        if n==0:
            for j,w in enumerate([7.98,5.37]):g.rr(c,x-4.,y-3.53+2.60*j,w,1.39,.38,0x646467)
        # The Key Points symbol needs subpixel edges even at the editorial macro scale.
        if n==2:
            for j,w in enumerate([4.,5.42,3.93]):
                g.rr(c,x-2.,y-3.37+2.66*j,w,1.34,.38,0x565659)
                g.disk(c,x-3.58,y-2.77+2.66*j,.64,0x565659)
        if n==3:sheet(c,x,y,1.,3,2,0x5d5d61)
    label(c,'Compose…',34.65,252.13)
    markup(c,22.90,252.03)
    return pixels(s)
def toolbar(c):
    # The single-note toolbar is kept at the same scale as the reference controls.
    for x,col in [(19.08,0xff5d58),(36.62,0xffbd2b),(54.36,0x28c840)]:
        g.disk(c,x,19.5,5.59,col)
        g.disk(c,x,19.5,5.4,0x111113,.107,.44)
    ui(c,TITLE,80.,19.46,11.18,'Semibold',0x444447)
    dx=W-289.
    for x,w in [(dx,175.),(dx+187.,96.)]:
        g.rr(c,x,7.,w,27.5,14.,0x24242f,.085,blur=7.1)
        g.rr(c,x,5.65,w,27.52,13.76,g.W)
        g.rr(c,x,5.65,w,27.52,13.76,0x5b5b69,.061,stroke=.35)
    muted=0xb0b0b3
    ui(c,'Aa',dx+15.93,19.44,11.87,'Text',muted,align=.5)
    for j in [-1.,1.]:
        y=19.5+j*3.
        g.disk(c,dx+40.18,y,2.,muted,stroke=.86)
        g.line(c,dx+45.,y,dx+51.22,y,.79,muted)
    sheet(c,dx+75.68,19.5,1.52,3,2,muted)
    for x,h in enumerate([1.73,3.47,5.29,3.88,2.29]):g.line(c,dx+100.+x*2.43,19.5-h,dx+100.+x*2.43,19.5+h,1.07,0x414145)
    g.path(c,[(dx+136.,18.1),(dx+129.8,24.63),(dx+127.66,26.75,124+dx,23.1),(dx+122.56,21.32,dx+125.46,18.1),(dx+130.5,13.42),(dx+133.1,11.55,dx+135.12,14.01),(dx+136.2,15.76,dx+134.27,17.4),(dx+128.85,22.48),(dx+126.82,24.41,dx+125.68,21.92),(dx+125.21,21.1,dx+126.39,19.8),(dx+131.64,14.96)],.96,INK)
    item(c,art(A/'guide263.png'),dx+160.28,19.41,14.66)
    x=dx+201.
    g.disk(c,x-2.,20.2,4.32,muted,stroke=.91)
    g.disk(c,x+4.,21.9,3.09,muted,stroke=.91)
    g.line(c,x+2.46,21.94,x+5.44,21.94,.65,muted)
    g.line(c,x+4.,20.41,x+4.,23.56,.65,muted)
    x=dx+235.
    g.path(c,[(x-2.9,17.48),(x-4.3,17.48,x-4.3,18.9),(x-4.3,24.14),(x-4.3,25.86,x-2.9,25.86),(x+2.9,25.86),(x+4.3,25.86,x+4.3,24.14),(x+4.3,18.9),(x+4.3,17.48,x+2.9,17.48)],.93,INK)
    g.line(c,x,21.,x,12.9,.94,INK)
    g.path(c,[(x-2.44,15.14),(x,12.58),(x+2.44,15.14)],.93,INK)
    for j in [-1.,0.,1.]:g.disk(c,dx+269.7+j*4.68,19.47,1.17,INK)
def document(result=False):
    s,c=begin(W,H,6)
    toolbar(c)
    ui(c,TITLE,X,68.,39.2,'Strong',tracking=-.036)
    if not result:
        for i,row in enumerate(Lines):
            path,w,m=g.shape(row,Body,Tracking)
            g.xf(c,X,Y+i*LH,FONT/m)
            c.translate(0,m*.302)
            c.drawPath(path,g.paint(0x303033))
            c.restore()
    else:
        for i,row in enumerate(DETAILS):
            y=BULLET_Y+i*LH
            g.disk(c,BULLET_X-.385*FONT,y-.033*FONT,.139*FONT,0x1b1b1e)
            path,w,m=labelshape(HEADS[i])
            g.xf(c,BULLET_X,y,FONT/m)
            c.translate(0,m*.302)
            c.clipRect(g.rect((w-.207)*m,-.155*m,.23*m,.178*m),sk.ClipOp.kDifference,doAntiAlias=False)
            c.drawPath(path,g.paint(0x1b1b1e))
            c.restore()
    return pixels(s)
def pointer(kind):
    s,c=begin(44,44,12)
    if kind=='beam':
        x,y=22.,22.
        for color,w in ((g.W,2.46),(0x16161a,1.02)):
            g.line(c,x,y-7.,x,y+7.,w,color)
            for a in [-1.,1.]:g.path(c,[(x-3.,y+7.13*a),(x,y+7.13*a,x,y+5.83*a),(x,y+7.13*a,x+3.,y+7.13*a)],w,color)
    else:g.pointer(c,12.5,9.76,.286,-5.,0x111113)
    return pixels(s)
def reading():
    s,c=begin(1920,1080,1.5)
    for i,row in enumerate(Lines):
        y=540.+(i-3)*1.36*102.
        if i==2:
            index,pre,post,lef,w,r=Entries[0]
            key=HEADS[0]
            em=102.*w/(labelshape(key)[1]+8/512.)
            inklabel(c,pre,195.,y,102.,Body,Tracking)
            inklabel(c,post,195.+102.*(lef+w),y,102.,Body,Tracking)
            inklabel(c,key,195.+lef*102.+4./512.*em,y,em,'Semibold',HEAD_LS)
        else:inklabel(c,row,195.,y,102.,Body,Tracking)
    return pixels(s)[:,:,3].copy()
def result_panel():
    p=document(True)
    p[int(95*6):]=0
    return p
def artboards():
    return dict(doc=document(False),result=result_panel(),menu=panel(),button=np.asarray(Image.open(A/'guide262.png').convert('RGBA')),
                arrow=pointer('arrow'),beam=pointer('beam'),read=reading())
def textures():
    path=C/'notes-4.npz'
    if not path.exists():np.savez(path,**artboards())
    return np.load(path)
if __name__=='__main__':
    with textures() as board:
        for k in board.files:print(k,board[k].shape)
        show(V/'dialog.png',np.asarray(Image.fromarray(board['menu']).resize((591,804))))

