"""Movement I. Firefox lifts the film out of its page; the top row becomes a sidebar."""
from camera import *

# One continuous take follows Firefox's PiP control out into desktop coordinates.
# The action passes from the foreground to the white tab row above the player.
TOGGLE=380
MENU=487
VERT=567
GROUP_BEAT=675
DEPTH=742
START_LIFT=384
END_LIFT=573
eye= lens(
    # frame   world x/y       zoom   roll  pitch yaw    point of regard on the film
    (298,   748,400,  1.832,    0,    0,    0,    960,540),
    (314,   757,399,  1.854,    0,    0,    0,    960,540),
    (329,   771,399,  1.896,   -.1,   0,    0,    960,540),
    (337,   873,445,  2.332,   -.6,  .6,   .5,    966,540),
    (353,  1123,531,  3.892,  -1.7, 2.6,  6.2,    986,539),
    (374,  1157,536,  4.12,   -.72, 2.2,  5.2,    980,536),
    (380,  1158,536,  4.13,   -.69, 2.1,  4.9,    981,536),
    (384,  1101,518,  3.72,   -.54, 2.0,  4.6,    981,536),
    (389,   902,448,  2.561,  -.16, 1.0,  4.2,    980,536),
    (395,   737,393,  1.903,   .41, -.4,  2.3,    977,530),
    (405,   697,383,  1.598,  1.43,-3.9,  -.7,    954,519),
    (416,   657,362,  1.334,  1.31,-5.7, -2.9,    918,521),
    (434,   649,359,  1.239,   .72,-3.3, -3.2,    879,532),
    (456,   649,347,  1.261,   .34,-2.5, -2.1,    881,534),
    (465,   647,327,  1.328,   .26,-2.7, -1.8,    885,524),
    (475,   606,137,  1.98,    .12,-5.1,  1.5,    863,473),
    (486,   543, 90,  2.36,   -.46,-2.8,  3.4,    826,396),
    (494,   547,101,  2.43,   -.58,-1.7,  3.8,    831,393),
    (509,   631,158,  2.95,   -.47,  .9,  2.1,    765,435),
    (533,   661,229,  4.12,   -.11, 1.3,   .7,    667,484),
    (551,   666,242,  4.42,   -.02,  .6,  .24,    648,506),
    (569,   667,242,  4.51,      0,   0,    0,    644,512),
    (575,   667,242,  4.52,      0,   0,    0,    643,513),
)
# The live player first leaves a dark recess, then falls into its true small size.
air=Rail(
    (384,    0, 96,1280,0),
    (389,   32,114,1225,-.12),
    (400,  167,148,1065,-1.92),
    (405,  268,177, 978,-3.10),
    (413,  516,208, 770,-3.85),
    (422,  749,305, 602,-1.32),
    (433,  836,364, 520, .24),
    (452,  844,371, 509,-.2),
    (476,  847,373, 506,-.4),
    (482,  847,373, 506,-.4),
    log=[2]
)
PIP_ACTIVE=384
MOUSE_CONTACT=(1240,516.5)
CONTEXT=(543,23)
SELECT=(750,243.2)
def flick(t):
    if t<START_LIFT-.5:
        xy=handmove(t,298,334,(766,665),(909,657),(1187,627),MOUSE_CONTACT,1.08,1.72)
        return xy,'hand' if 492<xy[1]<535 else 'arrow',tap(t,TOGGLE),smooth(t,299,307)
    if t<442:
        xy=handmove(t,384,420,MOUSE_CONTACT,(1101,482),(1148,438),(1171,454),1.28,1.93)
        return xy,'arrow',tap(t,TOGGLE),1
    if t<493:
        xy=handmove(t,442,484,(1171,454),(1013,128),(799,22),CONTEXT,1.25,1.62)
        return xy,'arrow',tap(t,MENU),1
    xy=handmove(t,497,539,CONTEXT,(639,22),(762,166),SELECT,1.43,1.87)
    return xy,'arrow',tap(t,VERT),1

def screen_fill(c,t):
    # The break on beat eleven changes the angle of the real film.
    with region(c,0,96,WIDTH,HEIGHT-96,7):
        defocus=6.4*span(t,337,354,383,401)
        with plane(c,defocus) as f:
            movie(f,video(t),WIDTH,HEIGHT-96,(.24,.19),1.037)
        pressed=tap(t,TOGGLE)
        pip_button(c,WIDTH,HEIGHT-96,smooth(t,300,311),smooth(t,329,344),pressed)

def hoist(c,t):
    lift=smooth(t,384,412)
    x,y,w,r=air(t)
    h=lerp(624,w*9/16,arrive(t,384,406,1.55))
    on=span(t,404,420,453,473)
    in_front(c,t,x,y,w,on,angle=r,tilt=6.8*wave(t,405,13),
            shadow_amt=smooth(t,384,397),lift=lift,height=h,
            zoom=lerp(1.037,1.012,lift),focus=mix((.24,.19),(.17,.18),lift))
# In the desktop closeups the PiP has its own lens. Unlike a page thumbnail,
# this player keeps its clock, its controls and its position over moving tabs.
free=lens(
    (438,  0,0,1.256,  .53,-3.1,-3.3, 1116,547),
    (454,  0,0,1.248,  .24,-1.2,-1.4, 1131,568),
    (479,  0,0, .858, .08,   0,   0, 1395,636),
    (492,  0,0, .769, 0,    0,   0, 1455,638),
    (518,  0,0, .915, 0,    0,   0, 1363,515),
    (548,  0,0,1.073, 0,    0,   0, 1294,389),
    (571,  0,0,1.079, 0,    0,   0, 1292,451),
    (594,  0,0, .962, 0,    0,   0, 1330,618),
    (610,  0,0, .864, 0,    0,   0, 1387,732),
    (629,  0,0, .892, 0,    0,   0, 1374,676),
    (651,  0,0,1.031, 0,    0,   0, 1298,422),
    (680,  0,0,1.038, 0,    0,   0, 1296,408),
    (726,  0,0,1.036, 0,    0,   0, 1296,406),
    (749,  0,0,1.05, 0,    0,   0, 1288,403),
    (770,  0,0,1.21, 0,    0,   0, 1218,373),
    (813,  0,0,1.295, 0,    0,   0, 1186,352),
    (880,  0,0,1.304, 0,    0,   0, 1183,351),
)
def player_mount(c,t):
    if t>=454:
        mount(c,free(t))
        return
    # Carry every corner into the new view. First project the player on the
    # moving desktop, then release it to its own lens over sixteen frames.
    # Both matrices map the same 512 × 288 player plane.
    x,y,w,r=air(t)
    h=w*9/16
    surface,tmp=canvas(1,1)
    mount(tmp,eye(t))
    pose(tmp,(w/2,h/2),(x+w/2,y+h/2),1,r,6.8*wave(t,405,13))
    tmp.scale(w/512,w/512)
    a=tmp.getTotalMatrix().get9()
    tmp.resetMatrix()
    mount(tmp,free(t))
    b=tmp.getTotalMatrix().get9()
    progress=smoother(t,438,454)
    c.concat(sk.Matrix.MakeAll(*(lerp(u/a[-1],v/b[-1],progress) for u,v in zip(a,b))))
def living(c,t):
    with local(c):
        player_mount(c,t)
        in_front(c,t,0,0,512,active=smooth(t,474,451),zoom=1.012,focus=(.17,.18))
def lift(c,t):
    # Macro hands focus from the live feed to its PiP toggle. The browser
    # itself remains focused until the second handoff to the context menu.
    if t>330:desktop(c,t,shade=.09)
    xy,style,pressed,op=flick(t)
    with local(c):
        mount(c,eye(t))
        blur=6.5*span(t,492,514,570,577)
        with plane(c,blur) as b:
            outer(b)
            if t<START_LIFT-.5:
                screen_fill(b,t)
            else:
                x,y,w,h=window(b,'dive',pip=1)
                with region(b,x,y,w,h,7):pip_hole(b,w,h,1)
        if START_LIFT-.5<=t<437.5:hoist(c,t)
        if 489<=t<575:
            power=smooth(t,489,494)
            hot=smooth(t,521,530)
            vertical_menu(c,*CONTEXT,power,hot,tap(t,VERT))
    if t>=437.5:living(c,t)
    with local(c):
        mount(c,eye(t))
        pointer(c,*xy,style,lerp(1.02,1.12,span(t,389,427,468,483)),pressed,op)

turn=lens(
    (573, 310, 23,2.38,   0, 0, 0, 810,381),
    (584, 310, 52,2.643,-.5,-.8,2, 917,402),
    (591, 310, 69,2.90,-1.10,-2.7,4.0,957,413),
    (603, 285, 76,2.81,-1.82,-4.8,3.4,946,396),
    (617, 210,113,2.828,-1.62,-3.2,-1.2,912,441),
    (634, 132,126,3.02, -.7,-1.4,-5.3,894,453),
    (651, 115,126,3.263,-.31,-.5,-5.4,885,452),
    (672, 113,126,3.34, -.18,-.2,-4.8,884,452),
    (683, 112,146,3.38, -.12, .8,-4.5,886,446),
    (699, 112,181,3.216,  .3,2.78,-3.5,887,441),
    (713, 113,185,3.14,   .5,2.2,-3.1,888,437),
    (728, 118,183,3.23,   .2,1.4,-2.2,884,437),
    (743, 126,178,3.306,   0, .8,-1.3,882,438),
    (750, 133,176,3.38,   0,.33,-.91,882,438),
)
def upright(c,t):
    """The same tab titles and favicons travel around the corner of the page."""
    if t<=582:
        x,y,w,h=window(c,'dive',pip=1)
        with region(c,x,y,w,h,7):pip_hole(c,w,h,1)
        return
    if t>=646:
        x,y,w,h=window(c,'dive',0,SIDE,0,1)
        with region(c,x,y,w,h,7):pip_hole(c,w,h,1)
        return
    d=arrive(t,585,630,1.8)
    width=SIDE*ease(t,588,630,2.23)
    browser_back(c)
    if width>0:
        rect(c,0,50,width,HEIGHT-50,grad((0,NBAR),(width,HEIGHT),['#EFEAFF','#F5F0FE','#F2ECFE']))
    foot=46+145*ease(t,583,607,1.64)
    fold=ease(t,608,638,2.16)
    left=width+(356*wave(t,610,13)*span(t,586,601,616,636))
    left=max(left,lerp(545,54,ease(t,612,645,1.71,2.13))*smooth(t,585,602))
    top=lerp(foot+50,50,fold)
    with region(c,left,top,WIDTH-left,HEIGHT-top,7):pip_hole(c,WIDTH-left,HEIGHT-top,1)
    if t<606:
        q=1-smooth(t,592,606)
        if q>.01:
            with opacity(c,q,(0,foot-1,WIDTH,52)):
                rect(c,0,foot,WIDTH,50,WHITE,op=.44)
                bar(c,WIDTH,'dive',foot,0,0)
    if t>599:
        q=arrive(t,599,625,2.23)
        with local(c,0,-52*(1-q)):
            with opacity(c,q,(0,-1,WIDTH,52)):bar(c,WIDTH,'dive',0,1,SIDE)
    if t<610:
        with opacity(c,smooth(t,610,595),(WIDTH-183,0,183,46)):
            windows(c,WIDTH,23);chevron(c,WIDTH-160,23,col=UI)
    # First separate the rows in y, then lock x. Their baselines stay level.
    a=ease(t,584,608,1.58,2.17)
    b=ease(t,587,611,1.7,1.9);bx=ease(t,601,629,1.69,2.2)
    d=ease(t,590,614,1.78,1.89);dx=ease(t,606,637,1.69,2.09)
    e=ease(t,593,617,1.78,1.91);ex=ease(t,612,645,1.71,2.13)
    tab(c,'dive',lerp(10,8,a),lerp(6,56,a),lerp(205,200,a),1,pip=1)
    group_chip(c,lerp(226,12,bx),lerp(10,100,b),lerp(96,100,bx))
    tab(c,'notes',lerp(327,8,dx),lerp(6,135,d),lerp(170,200,dx))
    px=lerp(516,25,ex);py=lerp(23,189,e)
    icon(c,'plus',px,py,16,LABEL)
    label(c,'New Tab',px+16,py+.4,13.2,LABEL,op=smooth(ex,.74,.98))
    for j,(ico,txt) in enumerate([('settings','Customize sidebar'),('star','Bookmarks'),('history','History')]):
        yy=HEIGHT-24-j*37;op=stage(t,606,626)
        icon(c,ico,25,yy,16,TINT,op)
        label(c,txt,41,yy,13,LABEL,op=op)

GO_GROUP=(92,115)
GO_DEPTH=(159,151)
def group_cursor(t):
    if t<688:
        pt=handmove(t,575,659,(400,23),(495,193),(226,196),GO_GROUP,1.52,1.88)
        return pt,'arrow',tap(t,GROUP_BEAT),'group',smooth(t,639,651)
    pt=handmove(t,688,726,GO_GROUP,(146,113),(155,121),GO_DEPTH,1.17,1.57)
    return pt,'arrow',tap(t,DEPTH),'depth',smooth(t,701,712)
def group(c,t):
    desktop(c,t,.14)
    pt,kind,down,where,hot=group_cursor(t)
    with local(c):
        mount(c,turn(t))
        with local(c):
            outer(c)
            if t<646:upright(c,t)
            else:
                x,y,w,h=window(c,'dive',0,SIDE,arrive(t,679,707,2.23),1,where,hot,down)
                with region(c,x,y,w,h,7):pip_hole(c,w,h,1)
        pointer(c,*pt,kind,1,down)
    living(c,t)
# Soundings takes over on the next downbeat. The live window stays at right.
soundings=lens(
    (748, 652,360,2.256, 0,0,0,924,540),
    (764, 651,360,2.194, 0,0,0,919,540),
    (783, 650,360,2.103, 0,0,0,905,540),
)
survey=lens(
    (782, 640,360,1.535,  0,0,0,960,540),
    (816, 640,360,1.510,  0,0,0,960,540),
    (846, 640,360,1.508,  0,0,0,960,540),
    (880, 640,360,1.522,  0,0,0,960,540),
)
def sounding_pip(c,t):
    q=smoother(t,749,819)
    x=lerp(847,821,q);y=lerp(373,294,q);w=lerp(506,450,q)
    in_front(c,t,x,y,w,active=.93*span(t,767,780,805,824),zoom=1.008)
def depth(c,t):
    with local(c):
        mount(c,soundings(t) if t<781.5 else survey(t))
        v=ease(t,758,816,1.78,2.7)
        with local(c):
            hot=1-smooth(t,755,770)
            x,y,w,h=window(c,'depth',0,SIDE,1,1,'depth',hot)
            shown=3700*ease(round(t),758,816,1.78,2.7)
            with region(c,x,y,w,h,7):depth_chart(c,w,h,depth=3700*v,time=t,readout=shown)
    living(c,t)
def act(c,t):
    if t<END_LIFT-.5:lift(c,t)
    elif t<748.5:group(c,t)
    else:depth(c,t)

