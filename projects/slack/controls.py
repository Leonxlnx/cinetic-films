"""Drawing primitives for the instructional desktop illustrations.
The compact 20-unit grid has separate dimensions for the button and the icon.
"""
from studio import *

BORDER=0xDEDCDD
DARK=0x2E2C2F
LIGHT=0xFFFDFB
CHROME=0x431047
BUTTON=0x6E3777
SELECT=0x631B69
END=0xE01E5A

def icon(c,key,x,y,size=20,col=DARK,sw=1.56,back=WHITE):
    with save(c,x,y,size/20,origin=(10,10)):
        def stroke(coords,w=sw,tint=col):mark(c,coords,tint,w)
        def rule(x1,y1,x2,y2,w=sw,tint=col):line(c,(x1,y1),(x2,y2),tint,w)
        def tile(x,y,w,h,r=2,width=sw,tint=col):box(c,x,y,w,h,tint,r,s=width)
        def ball(x,y,r,width=0,tint=col):disc(c,x,y,r,tint,s=width)
        def fill(coords,tint=col):mark(c,coords,tint)
        if key=='hash':
            rule(3,6.6,18.3,6.6);rule(1.7,13.4,17,13.4)
            rule(8.35,1.9,5.25,18.1);rule(14.75,1.9,11.65,18.1)
        elif key=='headphones':
            stroke([(2.63,13.8),(2.63,9.3),(2.63,5.06,5.84,1.98,10,1.98),(14.16,1.98,17.37,5.06,17.37,9.3),(17.37,13.8)])
            for j in [0,1]:
                with save(c,10,0,-1 if j else 1,zy=1,origin=(10,0)):
                    stroke([(2.63,10.7),(3.36,9.7,6.39,9.81,6.66,11.62),(6.66,16.43),
                          (6.59,17.9,4.2,17.91,3.39,16.9),(2.55,16.04,2.63,14.7,2.63,12.41)])
        elif key in ('down','up','next'):
            with save(c,10,10,1,0 if key=='down' else 180 if key=='up' else -90,origin=(10,10)):
                stroke([(4.4,7.3),(10,12.8),(15.6,7.3)])
        elif key=='person':
            ball(10,6.25,4,sw)
            stroke([(8.28,10.26),(4.4,11.41,2.3,13.54,2.3,15.46),(2.3,16.9,3.71,17.47,6.63,17.47),
                    (13.37,17.47),(16.29,17.47,17.7,16.9,17.7,15.46),(17.7,13.54,15.6,11.41,11.72,10.26)])
        elif key in ('more','vertical'):
            for z in [4.1,10,15.9]:
                if key=='vertical':ball(10,z,1.57)
                else:ball(z,10,1.55)
        elif key=='plus':
            rule(10,2.6,10,17.4);rule(2.6,10,17.4,10)
        elif key=='minus':rule(2.6,10,17.4,10)
        elif key=='close':
            rule(3.9,3.9,16.1,16.1);rule(16.1,3.9,3.9,16.1)
        elif key=='folder':
            stroke([(1.9,14.34),(1.9,5.63),(1.9,2.2,4.51,2.28,6.7,2.28),(7.7,2.3),(8.6,2.32,9.39,5.7,10.7,5.7),
                    (14.2,5.7),(17.7,5.7,18.1,6.6,18.1,9.86),(18.1,14.1),(18.1,16.27,17,17.49,14.8,17.49),
                    (5.3,17.49),(3,17.49,1.9,16.29,1.9,14.34)])
            rule(2.2,8.35,17.8,8.35)
        elif key in ('thread','messages'):
            q=[(17.27,13.94),(17.8,15.2,18.71,17.39,17.94,17.84),(17,18.5,15,17.41,13.89,17.02),
            (12.57,17.71,11.3,17.88,9.86,17.88),(5.15,17.88,1.84,14.48,1.84,10.04),(1.84,5.69,5.23,1.93,9.85,1.93),
            (14.61,1.93,18.13,5.41,18.13,9.88),(18.13,11.15,17.86,12.58,17.27,13.94)]
            if key=='thread':
                stroke(q);rule(6.6,8.77,13.6,8.77);rule(8.18,12.4,13.6,12.4)
            else:
                fill(q);rule(6.76,8.3,13.54,8.3,1.31,back);rule(8.74,11.72,13.54,11.72,1.31,back)
        elif key in ('canvas','add_canvas'):
            stroke([(11.21,2.4),(14.89,2.4),(16.99,2.4,17.94,3.76,17.94,5.23),(17.94,11.73),(11.77,17.88),
                    (5.29,17.88),(3.16,17.88,2.1,16.75,2.1,14.65),(2.1,9.26)])
            stroke([(11.43,17.72),(11.43,14.04),(11.43,11.92,12.52,11.01,14.58,11.01),(17.9,11.01)])
            if key=='add_canvas':
                rule(4.35,1.25,4.35,7.65);rule(1.15,4.45,7.55,4.45)
            else:
                stroke([(2.1,9.49),(2.1,5.2),(2.1,3.54,3.02,2.4,5.12,2.4),(11.51,2.4)])
                rule(6.85,6.91,13.13,6.91)
        elif key=='magnify':
            ball(8.47,8.26,6.01,sw);rule(12.96,12.97,17.84,17.84,sw*1.1)
        elif key=='return':
            stroke([(16.92,3.41),(16.92,11.39),(16.92,14.1,16.11,14.61,13.35,14.61),(2.65,14.61)])
            stroke([(6.17,10.1),(2.01,14.61),(6.17,18.09)])
        elif key=='mic':
            tile(7.23,1.78,5.54,10.49,2.76)
            stroke([(3.92,9.39),(3.92,12.97,6.33,15.36,10,15.36),(13.67,15.36,16.08,12.97,16.08,9.39)])
            rule(10,15.37,10,18.64);rule(7.9,18.53,12.1,18.53)
        elif key in ('camera','off'):
            if key=='camera':
                tile(1.76,4.6,11.05,10.8,2.1)
                stroke([(12.97,8.02),(17.28,5.57),(18.17,5.22,18.38,6.02,18.38,6.86),(18.38,13.14),
                        (18.38,14.05,18.08,14.75,17.38,14.45),(12.97,12.14)])
            else:
                stroke([(10.96,4.6),(4.24,4.6),(2.16,4.6,1.77,5.54,1.77,7.18),(1.77,12.81),(1.77,13.46,1.8,13.97,2.27,14.53)])
                stroke([(7.2,15.4),(10.2,15.4),(12.26,15.4,12.83,14.78,12.83,12.33),(12.83,9.93)])
                stroke([(12.99,12.15),(17.31,14.56),(18.18,15.03,18.39,14.27,18.39,13.31),(18.39,6.01)])
                rule(16.73,2.27,3.28,17.89)
        elif key=='screen':
            tile(1.5,2.58,17,11.25,1.73);rule(10,13.81,10,17.29);rule(6.52,17.48,13.48,17.48)
        elif key=='settings':
            ball(10,10,2.88,sw)
            pts=[]
            for j in range(8):
                for f,r in [(-.45,6.6),(-.32,6.8),(-.20,8.85),(.20,8.85),(.32,6.8)]:
                    a=(j+f)*pi*.25
                    pts.append((10+r*cos(a),10+r*sin(a)))
            stroke(path(pts,True))
        elif key=='smile':
            ball(10,10,8.01,sw)
            ball(7.04,8,1.07);ball(12.96,8,1.07)
            stroke([(6.58,11.35),(7.78,14.8,12.07,14.71,13.42,11.35)])
        elif key=='expand':
            tile(2.26,3.11,15.48,13.78,1.44)
            fill([(4.39,11.15),(4.39,14.63),(8.31,14.63)])
            fill([(11.9,5.31),(15.64,5.31),(15.64,8.74)])
        elif key=='share':
            fill([(3,2.08),(18.37,9.53),(18.37,10.47),(3,17.92),(3,11.55),(11.18,10),(3,8.45)])
        elif key in ('note','memo'):
            rule(7.4,5.78,17,5.78);rule(7.4,10.1,17,10.1);rule(7.4,14.45,17,14.45)
            if key=='note':
                for yy in (5.78,10.1,14.45):ball(3.09,yy,.84)
            else:
                fill([(3.43,1.26),(4.19,3.66),(6.87,4.45),(4.19,5.21),(3.45,7.6),(2.7,5.21),(.31,4.46),(2.7,3.66)])
                rule(2.39,10.09,4.03,10.09);rule(2.39,14.45,4.03,14.45)
        elif key=='levels':
            for j in range(4):box(c,2+j*4.5,14.66-j*3.86,2.36,2.95+3.86*j,col,.44)
        elif key=='pen':
            stroke([(2.6,17.42),(3.57,12.64),(13.04,3.16),(14.47,1.64,15.67,1.77,17.03,3.01),
                    (18.3,4.28,18.22,5.72,16.99,7.02),(7.49,16.5),(2.6,17.42)])
            rule(11.97,4.57,15.57,8.28)
        elif key=='wave':
            for j,h in enumerate([2.6,6.15,8.4,5.4,2.1]):rule(2.7+3.63*j,10-h,2.7+3.63*j,10+h,sw*1.26)
        elif key=='check':
            stroke([(3.22,9.86),(8,14.19),(16.78,5.66)],sw*1.24)
        elif key=='hand':
            # Raised hand in the call toolbar. A drawn substitute for the system emoji.
            q=path([(5.2,10.52),(4.24,4.98),(3.98,3.2,5.94,2.72,6.43,4.39),(7.51,8.81),
                    (7.02,2.19),(6.93,.44,9.01,.26,9.17,2.07),(9.89,8.48),(10.03,1.32),
                    (10.12,-.08,12.04,-.11,12.11,1.64),(12.08,8.77),(12.99,3.12),
                    (13.26,1.48,15.34,1.97,15.13,3.75),(14.83,10.47),
                    (16.71,7.68,19.36,8.19,18.42,10.11),(15.18,16.4),(13.8,19.55,8.12,20.72,5.74,17.2),
                    (.83,11.55),(-.12,10.45,1.42,8.39,3.04,10.11),(5.17,12.33)],True)
            mark(c,q,0xF9B131)
            stroke([(16.47,10.11),(15.34,12.55,11.91,12.17,11.01,15.24)],1.03,0xBB6D19)
            for x in [7.6,9.9,12.04]:rule(x,5.66,x+.09,8.32,.62,0xC97821)
        else:raise KeyError(key)

def arrow(c,x,y,size=54,squeeze=0,tint=0x19171C,white=WHITE,angle=0):
    """Press deformation is about the arrow point, in the coordinates of the target."""
    with save(c,x,y,size/24*(1-.14*squeeze),angle):
        q=path([(0,0),(.1,19.16),(4.81,14.57),(8.46,22.94),(12.07,21.38),(8.4,13.07),(15.24,13.04)],True)
        with save(c,0,.84):mark(c,q,BLACK,a=.23,blur=1.2)
        mark(c,q,white,2.42)
        mark(c,q,tint)

def pencil(c,x,y,size=58,rotation=0,tone=0x241F25):
    # The origin sits on the drawing tip, rather than at its center.
    with save(c,x,y,size/20,rotation):
        q=path([(0,0),(1.24,-5.35),(13.24,-17.35),(14.98,-19.,16.12,-19.34,18.18,-17.29),
                (20.09,-15.41,19.47,-13.75,18.12,-12.47),(6.11,-.52)],True)
        with save(c,.21,.53):mark(c,q,DARK,a=.25,blur=.86)
        mark(c,q,WHITE)
        mark(c,q,tone,1.72)
        line(c,(12.01,-16.13),(16.89,-11.24),tone,1.65)

def joinvalue(t,down,release):
    return min(ease(t,down-4,down),ease(t,release,release-1.6))

def lamps(c,x,y,gap=20,r=6.9):
    for i,k in enumerate((0xF8685B,0xFFC64F,0x64CD55)):disc(c,x+gap*i,y,r,k)

if __name__=='__main__':
    s,c=page(1340,600,1,PAPER)
    for i,label in enumerate('hash headphones down person vertical plus close folder messages thread add_canvas canvas magnify mic camera off screen settings smile expand share note memo levels pen wave check hand'.split()):
        x=85+136*(i%9);y=66+134*(i//9)
        icon(c,label,x,y,66,UI)
        ui(c,label,x,y+56,18,400,align='center')
    arrow(c,339,421,117)
    pencil(c,527,523,106)
    export(s,D/'cache'/'draw-controls.png')
