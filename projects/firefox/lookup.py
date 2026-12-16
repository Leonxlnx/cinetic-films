"""Movement II. Three sites in the same browser and a local page translation."""
from camera import *
from lift import free as previous_lens

ENTER=828
PLANKTON=863
PORALIA=917
ESTRAN=970
TRANS_ICON=1128
TRANS_ACT=1254
RETURN=1426
PICK=1429
TABS=('depth','plankton','blue','french')
MARKS=(868,922,975)
TAB_POS=((151,150),(150,188),(144,226),(154,265))
TRANS_CTL=(928,25)
PANEL_OK=(928.5,271.5)
# Desktop shot. The optic catches one site in the circular framing of the last.
tabs=lens(
    (828,640,360,1.509, 0,0,0,960,540),
    (866,640,360,1.521, 0,0,0,960,540),
    (887,640,360,1.509, 0,0,0,960,540),
    (916,640,360,1.521, 0,0,0,960,540),
    (945,640,360,1.509, 0,0,0,960,540),
    (970,640,360,1.518, 0,0,0,960,540),
    (993,640,360,1.505, 0,0,0,960,540),
    (1026,640,360,1.514, 0,0,0,960,540),
    (1047,669,330,1.622,-.05,-.3,.45,962,538),
    (1065,851,141,3.291, .3,-1.7,-1.2,979,543),
    (1080,905, 78,4.311, .51,-3.3,-4.7,967,546),
    (1104,918, 67,4.766, .32,-2.5,-4.9,952,555),
    (1129,924, 63,4.932, .17,-1.6,-4.4,949,556),
    (1136,918, 69,4.848, .14,-1.5,-3.9,937,555),
    (1153,801,155,3.369,-.52, .9,-1.3,739,544),
    (1169,787,168,3.249,-.48,1.12,-.9,706,542),
    (1190,785,169,3.248,-.17, .7,-.5,701,539),
    (1241,785,170,3.394,0,0,0,693,537),
    (1259,785,170,3.426,0,0,0,691,536),
    (1265,785,170,3.43, 0,0,0,690,536),
)
# The player has a fixed separate windowing context throughout page changes.
mezzanine=lens(
    (828,*previous_lens(828)),
    (836,0,0,1.277, 0,0,0,1203,391),
    (860,0,0,1.146, 0,0,0,1244,611),
    (881,0,0,1.121, 0,0,0,1255,651),
    (916,0,0,1.113, 0,0,0,1257,655),
    (950,0,0,1.11,  0,0,0,1258,656),
    (980,0,0,1.075, 0,0,0,1263,687),
    (1022,0,0,1.066,0,0,0,1266,694),
    (1063,0,0,1.01, 0,0,0,1298,705),
    (1117,0,0,.952, 0,0,0,1328,713),
    (1150,0,0,.887, 0,0,0,1385,656),
    (1189,0,0,.917, 0,0,0,1369,597),
    (1240,0,0,.926, 0,0,0,1360,584),
    (1262,0,0,.931, 0,0,0,1358,586),
    (1283,0,0,1.179,0,0,0,1201,657),
    (1325,0,0,1.196,0,0,0,1192,655),
    (1352,0,0,1.24, 0,0,0,1177,638),
    (1379,0,0,1.965, .4,-.92,-2.4,799,303),
    (1400,0,0,2.117,.12,-.58,-1.1,729,236),
    (1429,0,0,2.16, 0,0,0,707,224),
)
paper_rafter=lens(
    (1262,741,411,1.969,0,0,0,960,540),
    (1281,742,410,1.952,0,0,0,960,540),
    (1303,742,409,1.938,0,0,0,960,540),
    (1336,743,407,1.923,0,0,0,960,540),
    (1354,744,406,1.921,0,0,0,960,540),
    (1384,792,402,2.04,0,0,0,960,540),
    (1429,803,401,2.125,0,0,0,960,540),
)
# The translated and source headline share exactly one typographic baseline.
FR='Méduses de minuit'
EN='Midnight jellies'
HEADING=(384,66)
@memo(2)
def type_raster(eng):
    width,height=HEADING
    s,c=canvas(width*3,height*3)
    c.clear(0);c.scale(3,3)
    web(c,EN if eng else FR,5,33,37.5,WHITE,470)
    alpha=np.asarray(s.makeImageSnapshot())[:,:,3]
    return cv2.resize(alpha,HEADING,interpolation=cv2.INTER_AREA).copy()
@memo(1)
def bayer():
    pattern=np.array([[0,2],[3,1]])
    for _ in range(2):
        pattern=np.block([[4*pattern,4*pattern+2],[4*pattern+3,4*pattern+1]])
    return (pattern+.5)/64
@memo(20)
def replacement(n):
    w,h=HEADING
    # This one brief threshold change is restricted to the letters themselves.
    # No displaced fragments or afterimages. Its source is the translation.
    y,x=np.mgrid[:h,:w]
    step=3
    nx=x//step;ny=y//step
    bias=bayer()[ny%8,nx%8]
    travel=1.34*limit(n/13)-x/(2.8*w)
    order=limit(n/13)
    language=bias<travel
    fr,en=type_raster(0),type_raster(1)
    alpha=np.where(language,en,fr)
    # While an ink cell changes, sample its area at the coarser press screen.
    coarse=cv2.resize(alpha,(w//step,h//step),interpolation=cv2.INTER_AREA)
    alpha2=cv2.resize(coarse,(w,h),interpolation=cv2.INTER_NEAREST)
    column=np.abs(bias-travel)
    amount=np.minimum(1,np.maximum(0,(.49-column)*4))
    amount*=smooth(order,0,.19)*(1-smooth(order,.82,1))
    a=((1-amount)*alpha+amount*alpha2).astype(np.float32)/255
    shifted=((column<.11)&(amount>.65)&(alpha2>80))
    body=np.array([48,36,14],np.float32)
    warm=np.array([25,83,199],np.float32)
    cover=np.array([241,249,254],np.float32)
    colour=np.where(shifted[:,:,None],warm,body)
    matte=np.round(cover[None,None,:]*(1-a[:,:,None])+colour*a[:,:,None]).astype(np.uint8)
    im=cv2.cvtColor(matte,cv2.COLOR_BGR2BGRA)
    return sk.Image.fromarray(im,sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType)
def typed(c,t,x,y):
    i=round(t)-1283
    if 0<i<13:
        photo(c,replacement(i),x-5,y-33,*HEADING)
    else:web(c,EN if i>=13 else FR,x,y,37.5,INKSEA,470)
def reading(c,t):
    # The camera cuts from Firefox's Translate button to its page result.
    # The guide remains stationary through the short substitution.
    blur=13.8*ease(t,1356,1385,1.9)
    with plane(c,blur,.38) as p:
        mount(p,paper_rafter(t))
        with region(p,SIDE,NBAR,WIDTH-SIDE,HEIGHT-NBAR,7):
            x,y=index_page(p,WIDTH-SIDE,HEIGHT-NBAR,english=t>=1292,progress=t*.020,reveal=1,headline=False)
            typed(p,t,x,y)
def player_floating(c,t):
    with local(c):
        mount(c,mezzanine(t))
        show=smooth(t,1348,1364)
        hot=smooth(t,1372,1385)
        press=tap(t,RETURN)
        in_front(c,t,0,0,512,show,smooth(t,1387,1395),hot,press,zoom=1.012,focus=(.17,.18))
def city(c,t,key):
    if key=='depth':depth_chart(c,WIDTH-SIDE,HEIGHT-NBAR,3700,t)
    if key=='plankton':drifters(c,WIDTH-SIDE,HEIGHT-NBAR,stage(t,868,922))
    if key=='blue':gallery(c,WIDTH-SIDE,HEIGHT-NBAR,stage(t,922,975))
    if key=='french':index_page(c,WIDTH-SIDE,HEIGHT-NBAR,english=0,progress=t*.020,reveal=stage(t,975,1014))
def mouse(t):
    if t<879:
        pt=handmove(t,830,859,(385,310),(191,308),(148,214),TAB_POS[1],1.3,1.55)
        return pt,'plankton',smooth(t,844,855),tap(t,PLANKTON),smooth(t,831,840)
    if t<931:
        pt=handmove(t,885,911,TAB_POS[1],(167,196),(150,224),TAB_POS[2])
        return pt,'blue',smooth(t,894,905),tap(t,PORALIA),1
    if t<997:
        pt=handmove(t,939,965,TAB_POS[2],(140,242),(148,261),TAB_POS[3])
        return pt,'french',smooth(t,948,956),tap(t,ESTRAN),1
    if t<1151:
        pt=handmove(t,1008,1101,TAB_POS[3],(513,180),(661,-3),TRANS_CTL,1.36,1.57)
        return pt,'translate',smooth(t,1090,1099),tap(t,TRANS_ICON),1
    pt=handmove(t,1168,1226,TRANS_CTL,(840,77),(839,222),PANEL_OK,1.19,1.8)
    return pt,'translate',1,tap(t,TRANS_ACT),1
def browse(c,t):
    key=TABS[bisect_right(MARKS,round(t))]
    pt,hot,roll,press,alpha=mouse(t)
    if t>1033:desktop(c,t,.14)
    with local(c):
        mount(c,tabs(t))
        with plane(c,15*smooth(t,1137,1159),.34) as p:
            with local(p):
                if t>1033:outer(p)
                x,y,w,h=window(p,key,0,SIDE,1,1,hot,roll,press)
                with region(p,x,y,w,h,7):
                    with plane(p,12.4*span(t,1046,1054,1138,1159),.43) as p1:city(p1,t,key)
        if t>=1134:
            app=smooth(t,1134,1142)
            translator(c,928,43,app,smooth(t,1207,1219),press*(t>1155))
        pointer(c,*pt,'arrow',1.06,press,alpha)
    player_floating(c,t)
def guide(c,t):
    reading(c,t)
    player_floating(c,t)
    if t<1320:return
    pose0=mezzanine(t)
    target=pose0[6]+31*pose0[2],pose0[7]+31*pose0[2]
    pt=handmove(t,1323,1384,(1727,526),(1513,677),(1190,791),target,1.5,1.84)
    k=1.59+.47*smooth(t,1354,1386)
    pointer(c,*pt,'arrow',k,tap(t,RETURN),smooth(t,1324,1338))
def act(c,t):
    if t<1261.5:browse(c,t)
    else:guide(c,t)

