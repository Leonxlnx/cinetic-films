"""Artwork assembled from measurements of the public, running Grok Bot campaign demo.

The static pieces are separate from the camera, rounded surfaces, selection, cursor,
individual moving transcript rows and composer. Addresses and workspace names are examples.
"""
from studio import *
from desktop import glyph, sample
from graphics import profile_draw
LIGHT=(0xfcfcfc,0xf5f5f5,0xffffff,0x0a0a0a,0x757575,0x9f9f9f,0x111110,0xffffff)
DARK=(0x121212,0x0e0e0e,0x1f1f1f,0xf2f2f2,0xa0a0a0,0x858585,0xecece8,0x141414)
LATER='Send this on Thursday at 9 AM.'
QUESTION='Who should I invite?'
COMMAND='Everyone on the waitlist.'
RULER='Message Launch Bot'

@memo(512)
def shape(s,pt,w=440,k=-.01071):
    return lettering.shape(INTER,s,tracking=k,axes={'wght':w,'opsz':17.}).place(pt,0,0,align=0,center_ink=True)
def box(s,n=14,w=440,k=-.01071):
    return shape(s,n,w,k).ink[2]
def text(c,s,x,y,n=14,w=435,i=0x141414,align=0,k=-.01071,o=1):
    a=shape(s,n,w,k)
    ref=shape('Ae',n,w,k)
    with save(c):
        c.translate(x-a.ink[2]*align,y+ref.baseline-a.baseline-.14)
        c.drawPath(a.path,ink(i,o))
    return a
def system_buttons(c,theme):
    fg=theme[3];rc=theme[2]
    for j,key in enumerate((0xFF5F57,0xFEBC2E,0x28C840)):
        x=22+20*j
        c.drawCircle(x,22,6,ink(key))
        c.drawCircle(x,22,5.75,ink(0,.1,.5))
    for j,name in enumerate(('search','plus')):
        x=152+44*j
        c.drawCircle(x,29,18,ink(0,.044,blur=1.0))
        c.drawCircle(x,28,18,ink(rc))
        c.drawCircle(x,28,17.75,ink(fg,.106,.5))
        glyph(c,name,x,28,14,fg)

def lead(c,y,name,fragment,avatar,theme,skip=False,main=False,unread=False):
    bg,sidebar,rc,fg,shade,muted,action,inverse=theme
    if main:
        profile_draw(c,'13',38,y,33.13,fg,sidebar)
        c.drawCircle(51.2,y+13.2,6.42,ink(sidebar))
        c.drawCircle(51.2,y+13.2,4.8,ink(0xF59312))
        glyph(c,'pin',51.2,y+13.2,4.8,0xFFFFFF)
    elif not skip:profile_draw(c,avatar,38,y,33.03)
    text(c,name,64,y-9,14,518,fg,k=-.0062)
    a=text(c,fragment,64,y+10,13,408,shade,k=-.00586)
    if unread:c.drawCircle(200,y,3.8,ink(0x1680F3))
    assert a.ink[2]<(128 if unread else 141),(name,fragment,a.ink)
    return a

def left(c,theme=LIGHT,review=False):
    system_buttons(c,theme)
    lead(c,83,'Grok Bot','Your brief is ready','13',theme,main=True)
    for s,y in [('Campaign',135),('Inbox',349)]:
        text(c,s,20,y+1,13,430,theme[4],k=-.004)
    lead(c,181,'Launch Bot','Ready for review' if review else QUESTION,'launch',theme,skip=True)
    lead(c,239,'Data Bot','1,200 guests' if review else 'Waitlist updated','22',theme,skip=True)
    lead(c,297,'Media Bot','Invite ready' if review else 'Artwork ready','24',theme,skip=True)
    lead(c,395,'Leads','Replies sent','19',theme,unread=not review)
def island(c,x,y,theme=LIGHT):
    fill,fg=theme[2],theme[3]
    label='Launch Bot'
    w=box(label,14,514,-.006)+69.5
    with save(c):
        c.translate(x-w*.5,y)
        for amt,off,sig in ((.077,3.6,6.),(.052,1.8,2.1)):
            paint(c,1,-17+off,w-2,34,17,0x1c1c1c,amt,blur=sig)
        paint(c,0,-18,w,36,18,fill)
        paint(c,.25,-17.75,w-.5,35.5,17.75,fg,.089,.5)
        profile_draw(c,'launch',18,0,22.03)
        text(c,label,38,0,14,514,fg,k=-.006)
        with save(c):
            c.translate(w-17.5,0);c.scale(-1,1)
            glyph(c,'arrowRight',0,0,12,theme[5])
def art_type(c):
    # Campaign work in two sizes. The client provides the existing banner and date.
    write(c,'Demo Day',384,149,32,545,-.024,INTER,i=0xf8fdff)
    text(c,'Friday, 10 AM ET',384,182,12,496,0xd7f6fe,.5,k=-.0117)
def copy(c,theme=LIGHT):
    bg,sidebar,rc,fg,shade,muted,action,inverse=theme
    island(c,384,38,theme)
    text(c,'9:41 AM',384,99,12,417,shade,.5,k=-.006)
    art_type(c)
    text(c,LATER,384,234,14,420,inverse,.5)
    text(c,QUESTION,384,280,14,421,fg,.5)
    text(c,RULER,244,322,14,417,muted)
    text(c,COMMAND,244,362,14,420,fg)
    text(c,COMMAND,384,404,14,422,inverse,.5)
    # Space for the three tiny responding marks if the composer is active.
def keymap():
    # The caret moves only on complete shaped clusters, at an uneven speech rhythm.
    a=shape(COMMAND,14,420,-.01071)
    chars=a.clusters
    f0={0:0.,9:11.72,12:16.5,16:23.,24:36.4}
    times=[]
    rng=np.random.default_rng(8149)
    t=0.
    for j,g in enumerate(chars):
        t=f0.get(g.start,t)
        if times:t=max(t,times[-1]+.62)
        times.append(t)
        t+=rng.uniform(.691,1.43) if g.text!=' ' else 1.65
    first=[g.ink[0] for g in chars]
    last=[g.ink[2] for g in chars]
    print('timing',[(g.text,round(341+v,1)) for g,v in zip(chars,times)])
    row=[]
    for f in np.arange(330,411,.25):
        t=f-341
        i=np.searchsorted(times,t,side='right')-1
        if i<0:k=0.;caret=0.
        else:
            k=last[i]+.495 if i==len(chars)-1 else (last[i]+first[i+1])*.5
            caret=max(k,last[i]+1.11)
        row.append((k,caret,0.,0.))
    a=np.asarray(row,dtype='f')
    with (A/'enter.flt').open('wb') as h:
        h.write(struct.pack('<III',len(a),1,4));h.write(a.astype('<f4').tobytes())
def icons(c,theme=LIGHT):
    # Native 300-unit vectors for the 14 pt controls, at compositor density.
    for j,(key,tint) in enumerate([('add',0x6B6B6B if theme==LIGHT else 0xb7b7b7),('mic',theme[7]),('send',theme[7]),('computer',theme[3])]):
        glyph(c,key,j*32+16,16,14,tint)
def assemble(theme=LIGHT):
    dark=theme==DARK
    def draw(c):
        left(c,theme,review=dark)
        copy(c,theme)
    art=sample(draw,544,448,6)
    texture('after' if dark else 'docket',art)
    texture('lateicons' if dark else 'realicons',sample(lambda c:icons(c,theme),128,32,11))
    print('width for caption',box(LATER,14,420),'question',box(QUESTION,14,421),'command',box(COMMAND,14,420))
    # A composited sample of all ink on neutral foil, used only while aligning the elements.
    q=art.astype('f')
    mask=(q[...,3:4]/255.)
    grey=q[:,:,:3]+(1.-mask)*np.array([220.,220.,220.])
    img(np.clip(grey,0,255).astype('uint8')).resize((1088,896),Image.Resampling.LANCZOS).save(D/('late-ink.png' if dark else 'studio-ink.png'))
if __name__=='__main__':
    assemble(DARK if 'dark' in sys.argv else LIGHT)
    keymap()
