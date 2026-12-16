"""Move the source of the interaction onto a developing petal."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from stage import *
from interface import header,chat,fileIcon,lens
from code_ink import palette_text,EDITOR,CODE_X,CODE_Y,STEP,SPACE,FONT,INK_WEIGHT
from motion import curve

FILES=(
    ('app',0),('globals.css',1),('layout.tsx',1),('page.tsx',1),
    ('components',0),('lotus.tsx',1),('public',0),('site.js',1),
    ('plant.vert',1),('pond.frag',1),('package.json',0)
)
SOURCE=(P/'site.js').read_text(encoding="utf-8").splitlines()
LINE=next(i for i,s in enumerate(SOURCE) if 'function openLotus()' in s)
MATCH=431
STUDY=596

def editor(c,f):
    with move(c,*EDITOR):
        # Match the spacing of v0's Code pane, using only our local example.
        chat(c,stage=0,fade=land(376.,407.,f),progress=(f-371.)/60.)
        header(c,editor=True)
        panel(c,320.,50.,242.,760.,WHITE)
        label(c,'Files',335.,70.,13.4,BLACK,500,-.011,0)
        lens(c,534.,69.5,5.6,BLACK)
        panel(c,562.,50.,878.,760.,0xfafafa)
        label(c,'public/site.js',577.,70.,13.,BLACK,450,-.011,0)
        segment(c,320.,89.5,1440.,89.5,EDGE,1.)
        segment(c,319.5,50.,319.5,810.,EDGE,1.)
        segment(c,561.5,50.,561.5,810.,EDGE,1.)
        for k,(body,indent) in enumerate(FILES):
            y=106.+k*29.57
            selected=body=='site.js'
            x=339.+indent*13.
            if selected:panel(c,328.,y-13.,225.,26.,0xf0f0f0,7.)
            if body in ('app','components','public'):chevron(c,x,y,8.,i=MUTED)
            else:fileIcon(c,x,y,0x6d5aa9 if selected else MUTED)
            label(c,body,x+13.,y,13.2,BLACK if selected else MUTED,450,-.012,0)
        active=curve(f,(376.,104.,-2.),(388.,58.),(403.,10.),(414.,0.))
        with move(c):
            cut(c,562.,90.,878.,720.)
            for j in range(-13,15):
                i=LINE+j
                y=CODE_Y+STEP*j+active
                if i>=len(SOURCE):break
                if y<66 or y>610:continue
                label(c,str(i+1),603.,y,12.7,0x999999,400,0,1,tab=True)
                text=SOURCE[i].rstrip()
                # The text precedes and survives the plate crossing it.
                if 0<=j<=2 and f>=MATCH-.5:continue
                leftSpaces=len(text)-len(text.lstrip())
                shade=(1.-.39*smooth(402.,425.,f))*(1.-smooth(422.,449.,f)) if j not in (0,1,2) else 1.
                weight=INK_WEIGHT if 0<=j<=2 else 450
                palette_text(c,text.lstrip(),CODE_X+leftSpaces*SPACE,y,FONT,weight,shade)

def middle_pose(f):
    # Land the tip of the turning petal on the bud at x 904, y 138.
    # A small residual velocity survives to the plate change at F596.
    field=curve(f,(431.,3.43,-.012),(441.,2.88),(458.,1.604),(478.,1.192),(511.,1.097),(555.,.94),(575.,1.15),(596.,2.11,.006))
    cx=curve(f,(431.,.673,-.0012),(452.,.591),(478.,.508),(511.,.496),(555.,.5),(596.,.48338))
    cy=curve(f,(431.,.465,.0009),(459.,.493),(485.,.521),(515.,.518),(545.,.515),(557.,.511),(596.,.4545))
    # A shallow front sweeps physically down the blade past the type.
    front=curve(f,(431.,-.36),(471.,-.121),(486.,-.018),(502.,.092),(519.,.379),(532.,.687),(544.,1.018),(556.,1.31))
    angle=curve(f,(431.,.007,.0012),(452.,.091),(479.,.16),(502.,.174),(529.,.232),(551.,.43),(566.,.814),(584.,1.493),(596.,1.617,.002))
    release=curve(f,(431.,1.),(450.,.801),(468.,.653),(488.,.873),(527.,.971),(544.,.928),(572.,.463),(596.,.381))
    tilt=curve(f,(431.,.061),(456.,.16),(474.,-.085),(500.,-.061),(536.,-.097),(568.,-.548),(582.,-.334),(596.,-.069))
    sun=curve(f,(419.,-.144),(497.,.016),(544.,-.18),(596.,-.474))
    letter=1.-smooth(546.,557.,f)
    engraved=smooth(578.,596.,f)
    return mount(False,angle,tilt,release,field=field,cx=cx,cy=cy,time=.01*(f-424.),
                 matte=1. if f<456. else 0.,aperture=.91+3.41*smooth(504.,559.,f),ink=(letter,front,engraved,1.-smooth(431.,456.,f)),sun=sun)

def plate_pose(f):
    g=curve(f,(596.,.019),(626.,.082),(676.,.197),(713.,.21))
    a=curve(f,(596.,-.292,.002),(630.,-.147),(673.,.053),(713.,.16,.0026))
    # The published sample starts at the equivalent pose in its own viewport.
    return Pose(open=g,yaw=a,elev=.339,time=(f-595.)/60.,field=.749,target=.369,
                cy=.467,focal=.128,aperture=1.6,paper=1.,ink=(0.,0.,1.,0.))
def pigment(stage):
    f=stage.f;c=stage.c
    if stage.frame<STUDY:
        if f<=456.:
            editor(c,f)
            # The line remains sharp in the silence around the body text.
            if f>428.:
                panel(c,0.,0.,1920.,1080.,WHITE,a=smooth(428.,455.,f))
        if stage.frame>=MATCH:stage.specimen(middle_pose(f),path=middle_pose)
    elif stage.frame<643:
        p=plate_pose(f)
        if stage.variant=="B":p.ink=(0.,0.,0.,0.)
        stage.specimen(p)
    else:
        from studio import workshop
        workshop(stage)
