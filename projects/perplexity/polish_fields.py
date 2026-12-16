"""Revise source transfer, measured shadows, and photo registration."""
from machine import *
archive=P/'ref/early-fields'
archive.mkdir(exist_ok=True)
def read(file):
    old=archive/file
    if not old.exists():old.write_bytes((P/file).read_bytes())
    return old.read_text(encoding="utf-8-sig")
def save(file,content):
    (P/file).write_text(content,encoding='utf-8')
p=read('paper.py')
p=p.replace('''def rect(c,x,y,w,h,col=INK,r=0,a=1,s=0,b=0):''','''@lru_cache(maxsize=10)
def penumbra(w,h,r,col,b):
    # The only low-frequency raster here is a blurred shadow mask.
    # A 4 px sigma on this auxiliary plate is over Nyquist even for the
    # reduced shoulder. Actual type, rules and corners remain vectors.
    z=min(1.,4.18/b)
    pad=3.41*b+1./z
    U=math.ceil((w+2.*pad)*z)
    V=math.ceil((h+2.*pad)*z)
    ss=sk.Surface(U,V)
    cc=ss.getCanvas()
    cc.clear(sk.ColorTRANSPARENT)
    cc.scale(z,z)
    q=paint(col,1.,0.,b)
    cc.drawRoundRect(xywh(pad,pad,w,h),r,r,q)
    return ss.makeImageSnapshot(),pad,U/z,V/z
def rect(c,x,y,w,h,col=INK,r=0,a=1,s=0,b=0):''')
p=p.replace('''    q=paint(col,a,s,b)
    if r:c.drawRoundRect''','''    if b>=4. and not s:
        mask,pad,w0,h0=penumbra(float(w),float(h),float(r),col,float(b))
        brush=sk.Paint(Alphaf=sat(a))
        c.drawImageRect(mask,xywh(x-pad,y-pad,w0,h0),sk.SamplingOptions(sk.FilterMode.kLinear),brush)
        return
    q=paint(col,a,s,b)
    if r:c.drawRoundRect''')
save('paper.py',p)
o=read('opening.py')
o=o.replace('MENISCUS=0.','MENISCUS=.62').replace('NEGATIVE=0.','NEGATIVE=1.16')
o=o.replace('''def assemble(s):''','''def unlit(s,c):
    if 'opening_dark' not in s.assets:
        sheet=sk.Surface(s.w,s.h)
        p=sheet.getCanvas()
        p.scale(s.z,s.z)
        blue_black(p)
        s.assets['opening_dark']=sheet.makeImageSnapshot()
    c.save()
    c.resetMatrix()
    c.drawImage(s.assets['opening_dark'],0.,0.)
    c.restore()
def assemble(s):''')
o=o.replace('blue_black(c)','unlit(s,c)')
save('opening.py',o)
a=read('answer.py')
a=a.replace('''    if 424<f<503:
        visible=watch(f,424,435,488,499)
        y=CLAIM_Y-91.-9.*smooth(f,424,441)-64.*(1.-selected)''','''    if 424<f<495:
        visible=watch(f,424,435,488,494.)
        # Keep the departing popover outside the selected line.
        y=y0-91.-9.*smooth(f,424,441)-43.*(1.-selected)''')
a=a.replace('''        line(c,-24.,25.,PANEL_W+24.,25.,HAIR,.78,a)''','''        line(c,-24.,25.,PANEL_W+24.,25.,HAIR,.78,a*smooth(f,500.,507.))''')
a=a.replace('''        xd=mix(CITE[0]+SCALE*18.,PANEL_X+37.*PANEL_Z,q)''','''        # The physical citation can expand rapidly while the letters
        # cross a gentler arc inside it. The badge edge always leads.
        label=curve(f,488,527,(.31,.062,.61,.981))
        xd=mix(CITE[0]+SCALE*18.,PANEL_X+37.*PANEL_Z,label)''')
a=a.replace('    if f<511.:','    if f<500.:')
save('answer.py',a)
f=read('film.py')
f=f.replace("261,275,.257,8","261,275,.186,7")
f=f.replace("494,509,.225,9","494,509,.169,6")
f=f.replace("137,154,.214,8","137,154,.202,7")
save('film.py',f)
co=read('computer.py')
co=co.replace('triangle(f,865.,879.,892.)','triangle(f,865.,880.,892.)')
save('computer.py',co)
m=read('soundtrack.py')
m=m.replace("(879,'Computer becomes the selected mode')","(880,'Computer is pressed for the follow-up')")
save('soundtrack.py',m)
md=read('credits.md')
md=md.replace("The simulation integrates wavelength-dependent thin-film reflection.","The simulation integrates wavelength-dependent thin-film reflection. The spectral conversion uses [Chris Wyman, Peter-Pike Sloan and Peter Shirley’s analytic approximation of the CIE XYZ functions](https://jcgt.org/published/0002/02/01/).")
save('credits.md',md)
me=read('media.py').replace('""""Read the top','"""Read the top')
save('media.py',me)
