"""Readable Android controls in display-independent units.
Hierarchy from Google's published Translate demonstration, Play gallery and
region-selection documentation. The camera tab strip uses the Search Live UI.
"""
from lettering import *
from ink import box
DARK=0x202124
GREY=0x5F6368
BLUE=0x4285F4
INK=0x1F1F1F
WIDTH=412
HEIGHT=916
@cache
def item(name,colour):
    src=(D/'type/icons'/f'{name}.svg').read_text('utf8')
    src=src.replace('<svg ',f'<svg fill="#{colour:06x}" ',1)
    return sk.SVGDOM.MakeFromStream(sk.MemoryStream(src.encode('utf8')))
def icon(c,name,x,y,size,color=W):
    xf(c,x-size*.5,y-size*.5,size/24.)
    item(name,color).render(c);c.restore()
def label(c,text,x,y,size=14.,weight=500,color=W,align=.5):
    type_on(c,text,x,y,size,weight,color,track=-.011,align=align)
def status(c):
    # The clock and battery are ordinary, fictional Android status data.
    label(c,'20:18',39,21,13.,600)
    for k in range(4):
        h=2.+2.65*k
        rr(c,332.+k*3.,26.-h,2.1,h,.49,W)
    path(c,[(315.,16.),(322.,10.,330.,16.),(322.5,26.)],i=W,closed=True)
    rr(c,351.,14.,28.,13.,5.3,W,.79)
    rr(c,355.,14.,24.,13.,5.3,W)
    label(c,'84',366.,20.5,10.,680,DARK)
    disk(c,392.,20.,2.15,0x68D391)
    icon(c,'close',28.,70.,24.)
    icon(c,'flash_off',69.,70.,23.)
    label(c,'Google Lens',206,70,21.,500)
    icon(c,'history',348.,70.,23.)
    icon(c,'more_vert',386.,70.,22.)
    # Small camera at the center of the actual display glass.
    disk(c,206.,21.,7.82,0x050608)
    disk(c,206.,21.,4.7,0x171C26)
    disk(c,206.,21.,3.02,0x0C1118)
    disk(c,204.,19.5,1.08,0x4C5461)
def focus(c):
    for x,sx in [(54.,1),(358.,-1)]:
        for y,sy in [(245.,1),(561.,-1)]:
            p=[(x+sx*43.,y),(x+sx*17.,y,x,y+sy*17.,x,y+sy*43.)]
            path(c,p,1.37,W,.61)
def navigation(c,translation):
    rr(c,44.,824.,324.,51.,25.5,0x111314,.66)
    rr(c,158. if translation else 49.,829.,123. if translation else 105.,41.,20.5,0x131314,.88)
    icon(c,'search',74.,849.5,19.)
    label(c,'Search',114.,849.7,14.,520)
    icon(c,'translate',179.,849.5,19.)
    label(c,'Translate',231.,849.6,14.,530)
    for k,h in enumerate([8.,16.,11.,6.]):
        line(c,301.+4.*k,849.5-h*.5,301.+4.*k,849.5+h*.5,1.96,W)
    label(c,'Live',336.,849.6,14.,530)
    rr(c,155.,901.,102.,4.4,2.2,W,.91)
    disk(c,206.,762.,44.,W,.98,2.47)
    disk(c,206.,762.,38.7,W)
    icon(c,'translate' if translation else 'search',206.,762.,27.,DARK)
    disk(c,84.,762.,27.,0x161719,.58)
    disk(c,84.,762.,27.,W,.93,2.19)
    icon(c,'image',84.,762.,23.)
def picker(c,identified):
    # Translate filter, prior to and after the automatic language read.
    rr(c,75.,120.,262.,40.,20.,W,.938)
    rr(c,75.,120.,262.,40.,20.,DARK,.12,.8)
    for x,y,n in [(95.,140.,6.86),(103.,133.8,3.98),(104.4,145.,2.18)]:
        path(c,[(x,y-n),(x+.18*n,y-.18*n,x+n,y),(x+.18*n,y+.18*n,x,y+n),
                (x-.18*n,y+.18*n,x-n,y),(x-.18*n,y-.18*n,x,y-n)],i=GREY,closed=True)
    label(c,'Japanese' if identified else 'Auto-detect',163.,140.,16.,460,DARK)
    icon(c,'arrow_right_alt',231.,140.,22.,GREY)
    label(c,'English',280.,140.,16.,460,DARK)
def result(c):
    for x,kind in [(36.,746.,),(376.,746.)]:
        disk(c,x,kind,20.4,W)
        icon(c,'crop' if x>206. else 'filter_list',x,kind,20.,GREY)
    rr(c,0.,783.,412.,180.,22.,W)
    rr(c,194.,791.,24.,3.44,1.72,0xDADCE0)
    label(c,'Translated text',24.,818.,18.,500,DARK,align=0.)
    rr(c,16.,843.,81.,33.,16.5,0xDADCE0,1.,1.)
    rr(c,106.,843.,151.,33.,16.5,0xDADCE0,1.,1.)
    label(c,'Copy all',56.,859.3,14.,500,DARK)
    icon(c,'translate',124.,859.,17.,BLUE)
    label(c,'Open in Translate',190.,859.3,13.66,500,DARK)
    rr(c,155.,901.,102.,4.,2.,DARK,.91)
def layout(scale=3.,mode=0):
    page,c=sheet(WIDTH,HEIGHT,scale)
    if mode<3:
        status(c)
        if mode==0:focus(c)
        if mode>0:picker(c,mode==2)
        navigation(c,mode>0)
    if mode==3:result(c)
    if mode==4:
        # The newly typeset word in the capture. A fine keyline follows
        # the original light outline painted behind the black Japanese ink.
        type_on(c,'Ramen',206.,416.,52.5,650,0xFFEACD,track=-.029,stroke=2.7)
        type_on(c,'Ramen',206.,416.,52.5,650,0x221414,track=-.029)
    return page.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
def art(s):
    if 'interface' not in s.bank:
        scale=4.25 if s.fine else 2.95
        names=['searchUI','translateUI','detectedUI','sheetUI','wordUI']
        s.bank['interface']={key:s.texture(layout(scale,i)) for i,key in enumerate(names)}
    return s.bank['interface']
if __name__=='__main__':
    for i in [0,1,2,3,4]:
        m=layout(1.,i)
        a=m[...,3:4]/255.
        q=np.clip(m[...,:3]+(1.-a)*np.array([122.,71.,58.],dtype='f4'),0.,255.).astype('u1')
        Image.fromarray(q).save(D/'prev'/f'plate-{i}.png')

