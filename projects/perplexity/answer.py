"""Perplexity answer, citation check and evidence. No cursor choreography.

These are a compact staged excerpt of the web UI. The quote is unchanged
from the CC BY 4.0 UCF Pressbooks edition. See credits.md for the source.
"""
from frame import *
import opening as op

CLAIM='The thinnest part reflects almost no light.'
BOOK='Interference in Thin Films – University Physics Volume 3'
DOMAIN='pressbooks.online.ucf'
QUOTE='The bubbles are darkest where they are thinnest.'
SUPPORT='Sources that support this claim:'
SCALE=2.86
LEFT=960.-.5*520*SCALE
RIGHT=1920.-LEFT
TAB_Y=216.
ASK_Y=401.
ACTIVITY_Y=549.
CLAIM_Y=755.
C_WT=450
C_SIZE=18.1*SCALE
C_LS=-.011
C_WIDTH=width(CLAIM,C_SIZE,C_WT,C_LS)
SELECT='#bbdafe'
EVIDENCE='#1e676c'
SUIT='#387451'
PANEL_Z=3.15
PANEL_W=454.
PANEL_X=960-PANEL_Z*PANEL_W*.5
HEADER_NOSE=207.
PANEL_Y=347.
LABEL_Y=472.
SOURCE_TOP=553.
SOURCE_H=101.*PANEL_Z
Q_LEFT=PANEL_X+26.*PANEL_Z
Q_BASE=SOURCE_TOP+76.5*PANEL_Z
Q_SIZE=15.16*PANEL_Z
Q_WT=436
Q_LEN=width(QUOTE,Q_SIZE,Q_WT)
FIELD_X=RIGHT-((26.+width(op.ASK,16.3,op.ASK_WT))*SCALE)
FIELD_Y=ASK_Y-19.*SCALE
FIELD_W=RIGHT-FIELD_X
FIELD_H=38.*SCALE
FIELD_R=14.*SCALE
SOURCE_X=LEFT+C_WIDTH+17.
SOURCE_W=(width(DOMAIN,11.2,485)+28.)*SCALE
CITE=SOURCE_X,CLAIM_Y-9.*SCALE,SOURCE_W,18.*SCALE
START=254
HANDOFF=488
RELEASE=608
# The source moves only after the claim has risen above its first edge.
CLEAR_CLAIM=495.

def ask_point(v):
    goalX=FIELD_X+13.*SCALE
    goalY=ASK_Y
    return (mix(op.TX,goalX,v),bez2(op.TY,op.TY+8.,goalY,v))
def group_field(f):
    v=curve(f,254,286,(.43,.01,.17,1.))
    old=(op.WX,op.WY,op.WIDGET*op.Z,op.WH*op.Z,16.*op.Z)
    new=(FIELD_X,FIELD_Y,FIELD_W,FIELD_H,FIELD_R)
    q=ask_point(v)
    # The composer closes into a compact user question while the words
    # retain exactly their opposed margins. Its rim travels past the camera
    # in the same direction as the rising question.
    x=mix(old[0],new[0],v)
    y=q[1]-mix(op.Z*114.,19.*SCALE,v)
    w=mix(old[2],new[2],v)
    h=mix(old[3],new[3],v)
    return (x,y,w,h,mix(old[4],new[4],v)),q,v
def submit(c,s,f):
    """Collapse the exact input into the user position. No scale animation."""
    (x,y,w,h,r),q,v=group_field(f)
    if f<270:
        logo_a=1.-curve(f,254,269,(.33,.03,.35,1.))
        with crop(c,557.,153.,806.,142.*logo_a+1.):
            mark(c,960.,223.+61.*(1.-logo_a),474.,'wordmark',INK)
    if v<1.:
        a=(1.-v)
        rect(c,x-1.,y+.4*op.Z,w+2.,h,'#36878a',r,.118*a,b=16.*op.Z)
        rect(c,x,y+2*op.Z,w,h,'#52483b',r,.055*a,b=4.*op.Z)
    rect(c,x,y,w,h,tint(WHITE,'#f3f2f0',v),r)
    if v<1.:rect(c,x,y,w,h,tint('#94b5b6','#e4e3df',v),r,1-v,.83*op.Z)
    if f<274.:
        with crop(c,x+.5,y+.5,w-1,h-1,r):
            alive=smooth(f,272,259)
            if alive>0:
                with alpha(c,alive,(x,y,w,h)):
                    by=q[1]+(op.WH-28.6-114.)*op.Z+smooth(f,255,269)*22.
                    with local(c,x,by,op.Z):
                        ui.toolbar(c,w=op.WIDGET,send=1.,hot=smooth(f,258,254),
                                   hit=smooth(f,262,254),working=smooth(f,254,260))
            # The image has been sent. Preserve its true square until the
            # question takes the last of the field's vertical extent.
            py=q[1]-99.*op.Z
            pw=op.WP[2]
            place(c,op.photo(s),x+17.*op.Z,py,pw,pw,8.*op.Z,smooth(f,270,258))
    txt(c,op.ASK,*q,op.ASK_S*mix(op.Z,SCALE,v),INK,op.ASK_WT)
def add_tabs(c,f,retire):
    if f<263 or retire>=1:return
    q=curve(f,263,287,(.19,.47,.23,1.))
    with alpha(c,smooth(f,264,277)*smooth(retire,1.,.04),(140.,0.,1640.,321.)):
        y=TAB_Y-73.*(1.-q)-96.*retire
        scale2=SCALE*.902
        with local(c,LEFT,y,scale2):
            ui.tabs(c,0,520*SCALE/scale2)
def activity(c,f,retire):
    if f<273 or retire>=1:return
    # Real web search status, replaced as a whole after this excerpt.
    q=curve(f,273,300,(.19,.48,.21,1.))
    y=ACTIVITY_Y+(1.-q)*29.-44.*retire
    a=smooth(f,273,287)*smooth(retire,1.,0.)
    with local(c,LEFT,y,SCALE):
        with alpha(c,a,(-4.,-16.,271.,32.)):
            settled=smooth(f,324,341)
            if settled<1.:
                with crop(c,-2.,-14.,270.,28.):
                    ui.activity(c,0.,-27.*settled,'Searching the web',0.)
            if settled>0.:
                with crop(c,-2.,-14.,270.,28.):
                    h=27.*(1.-settled)
                    z=txt(c,'Completed 2 steps',0.,h,14.,MUTE,437)
                    ui.icon(c,'right',z+12.,h,MUTE)
def response(c,f):
    stage=curve(f,488,523,(.38,.03,.18,1.))
    x0=mix(LEFT,PANEL_X,stage)
    y0=mix(CLAIM_Y,PANEL_Y,stage)
    size=mix(C_SIZE,15.62*PANEL_Z,stage)
    wt=int(round(mix(C_WT,515,stage)))
    sel=curve(f,390,425,(.29,.0,.22,1.))
    selected=smooth(f,508,488)
    if sel>0. and selected>0.:
        rect(c,x0-.032*size,y0-.592*size,C_WIDTH*sel+.064*size,1.234*size,SELECT,.012*size,selected)
    if f>=348.:
        txt(c,CLAIM,x0,y0,size,tint(INK,EVIDENCE,smooth(stage,0.,.66)),wt,ls=C_LS)
    elif f>=303.:
        a=curve(f,303,331,(.24,.57,.18,1.))
        b=curve(f,311,348,(.17,.54,.24,1.))
        # Two complete phrases. No typewriter.
        z=letter_x(CLAIM,'reflects',size,wt,C_LS)
        with crop(c,x0-4.,y0-size*.8,C_WIDTH+11.,size*1.428):
            txt(c,'The thinnest part',x0,y0+1.56*size*(1.-a),size,INK,wt,ls=C_LS)
            txt(c,'reflects almost no light.',x0+z,y0+1.56*size*(1.-b),size,INK,wt,ls=C_LS)
    # A tag becomes the light background of its own evidence, expanding
    # independently of the sentence moving to its final claim position.
    if f>=333. and f<488.:
        q=curve(f,333,360,(.16,.54,.24,1.))
        with local(c,SOURCE_X,CLAIM_Y+15.*(1.-q),SCALE):
            ui.inline(c,0.,0.,DOMAIN,num=0,a=smooth(f,333,349))
    if 424<f<495:
        visible=watch(f,424,435,488,494.)
        # Keep the departing popover outside the selected line.
        y=y0-91.-9.*smooth(f,424,441)-43.*(1.-selected)
        x=LEFT+C_WIDTH-116.*SCALE
        with local(c,x,y,SCALE):
            ui.check_menu(c,0.,0.,hover=smooth(f,446,465),hit=triangle(f,480,488,495),a=visible)
def header(c,f,collapse):
    if f<=494:return
    base=PANEL_X; z=PANEL_Z
    q=curve(f,494,519,(.18,.54,.25,1.))
    a=smooth(f,494,516)*(1.-collapse)
    with local(c,base,HEADER_NOSE+41*(1.-q)-146.*collapse,z):
        ui.icon(c,'close',2.,0.,MUTE,a)
        ui.icon(c,'fit',30.,0.,MUTE,a,.93)
        mark(c,61.,0.,17.3,'symbol',INK,a)
        txt(c,'1 source found',77.,0.,14.89,INK,490,a=a)
        line(c,-24.,25.,PANEL_W+24.,25.,HAIR,.78,a*smooth(f,500.,507.))
    lift=curve(f,507.,527.,(.24,.49,.21,1.))
    with local(c,base,LABEL_Y+23.*(1.-lift)-46.*collapse,z):
        txt(c,SUPPORT,0.,0.,14.52,MUTE,432,a=a*smooth(f,507.,521.))
def source_rect(f):
    q=curve(f,CLEAR_CLAIM,524,(.28,.01,.18,1.))
    x=mix(CITE[0],PANEL_X,q)
    y=mix(CITE[1],SOURCE_TOP,q)
    w=mix(CITE[2],PANEL_W*PANEL_Z,q)
    h=mix(CITE[3],SOURCE_H,q)
    r=mix(5.*SCALE,10.*PANEL_Z,q)
    return x,y,w,h,r
def source(c,f,collapse=0.,draw_quote=True):
    if f<488:return
    x,y,w,h,r=source_rect(f)
    rect(c,x,y,w,h,tint('#f1efed',TILE,smooth(f,488,516)),r,1.-collapse)
    with crop(c,x,y,w,h,r):
        q=curve(f,CLEAR_CLAIM,524,(.28,.01,.18,1.))
        baseline=SOURCE_TOP+23.4*PANEL_Z
        # The physical citation can expand rapidly while the letters
        # cross a gentler arc inside it. The badge edge always leads.
        label=curve(f,CLEAR_CLAIM,527,(.31,.062,.61,.981))
        xd=mix(CITE[0]+SCALE*18.,PANEL_X+37.*PANEL_Z,label)
        yd=mix(CLAIM_Y,baseline,q)
        sd=mix(11.2*SCALE,12.76*PANEL_Z,q)
        t=width(DOMAIN,sd,485)
        sx=mix(CITE[0]+SCALE*9.75,xd+t+PANEL_Z*10.4,q)
        sy=mix(CLAIM_Y,baseline,q)
        # When moving the shield across the domain, reserve one motion
        # on each side so the green icon never passes through the text.
        if q<.5:
            ui.icon(c,'shield',xd-8.25*SCALE,yd,SUIT,(1-collapse)*smooth(q,.46,.17),SCALE*.74)
        else:
            ui.icon(c,'shield',xd+t+10.4*PANEL_Z,yd,SUIT,(1-collapse)*smooth(q,.63,.94),PANEL_Z*.76)
        txt(c,DOMAIN,xd,yd,sd,tint('#59564f',MUTE,q),485,a=1.-collapse)
        come=smooth(f,516,526)*(1.-collapse)
        ui.icon(c,'globe',PANEL_X+21.6*PANEL_Z,baseline,MUTE,come,PANEL_Z*.76)
        txt(c,BOOK,PANEL_X+16.*PANEL_Z,SOURCE_TOP+49.1*PANEL_Z+24.*(1.-come),16.1*PANEL_Z,INK,473,a=come,ls=-.006)
        rect(c,PANEL_X+16.*PANEL_Z,Q_BASE-PANEL_Z*9.65,1.51*PANEL_Z,19.5*PANEL_Z,'#94b4b6',.72*PANEL_Z,come)
        if draw_quote:
            z=curve(f,517,549,(.21,.02,.23,1.))
            show=smooth(f,518,529)
            rect(c,Q_LEFT-2.,Q_BASE-Q_SIZE*.566,(Q_LEN+4.)*z,1.173*Q_SIZE,'#d7e6e5',1.,show)
            txt(c,QUOTE,Q_LEFT,Q_BASE,Q_SIZE,tint(INK,EVIDENCE,z),Q_WT,a=show)
def draw(s):
    f=s.f
    c=s.start(PAPER)
    if f<500.:
        q=curve(f,485,500,(.38,.0,.23,1.))
        add_tabs(c,f,q)
        if q>0.:
            with alpha(c,1.-q,(530.,211.,1230.,261.)):
                with local(c,0.,-101.*q):
                    submit(c,s,f)
        else:submit(c,s,f)
        activity(c,f,q)
    response(c,f)
    header(c,f,0.)
    source(c,f)

def inspect():
    print('field',FIELD_X,FIELD_Y,FIELD_W,FIELD_H)
    print('answer origin',LEFT,CLAIM_Y,'size',C_SIZE,'length',C_WIDTH,'citation end',SOURCE_X+SOURCE_W,'target',RIGHT)
    print('evidence title',width(BOOK,16.1*PANEL_Z,473,-.006),'limit',(PANEL_W-32.)*PANEL_Z)
    print('quote',Q_LEFT,Q_BASE,Q_SIZE,Q_LEN,'limit',(PANEL_W-45.)*PANEL_Z)
    print('support',PANEL_X,LABEL_Y,'card',PANEL_X,SOURCE_TOP,PANEL_W*PANEL_Z,SOURCE_H)
def still(f):
    class Spec:
        dim=(1920,1080)
        stage=None
        assets={}
        quality=1
    s=Frame(Spec(),f)
    draw(s)
    Image.fromarray(s.finish()).convert('RGB').resize((960,540),Image.Resampling.LANCZOS).save('proofs/answer-layout.jpg',quality=96,subsampling=0)
if __name__=="__main__":
    if len(sys.argv)>1:
        if sys.argv[1]=='still':still(int(sys.argv[2]))
        else:proof('answer-a',[(t,draw) for t in (264,287,323,375,470,502,541,600)],width=634,cols=2,native=[4,6])
    else:inspect()
