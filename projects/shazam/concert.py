from facets import *

def curtain(b):
    lead=1.-ease(b,-.12,.695)
    kick=gauss(b,2.185,.239)
    dive=gauss(b,4.173,.334)
    gust=gauss(b,6.99,.306)
    breath=ease(b,2.42,3.994)
    flight=ease(b,6.19,7.61)
    pos=(-1.327*lead+.83*kick-.89*dive+.72*flight,
         .533*lead-.083*kick+.48*dive-.453*gust,
         3.193-1.865*lead-.477*kick-.424*dive-.29*breath+.22*ease(b,4.,4.71)-2.51*flight+.044*sin(b*2.18+.61))
    aim=(-.972*lead-.033*breath+.176*dive-.48*flight,.016*sin(b*2.75)-.07*dive+.212*flight,0.)
    roll=16.*lead-9.*kick+8.*dive+18.*flight
    surfaces=cardframe(b)
    volume=.72*kick+.84*dive+.97*lead+gust
    return Print(b,pos,aim,60.,roll,surfaces,soft(b,1.96,2.52),
                   .061*kick+.079*dive+.103*lead,volume,0)
def concert(b,n=BANDS):
    a=1.-ease(b,-.08,.736)
    roll=gauss(b,2.16,.286)
    dive=gauss(b,4.12,.33)
    values=[]
    for j in range(-9,n+9):
        x=(j+.5)/n-.5
        u=x*2.
        start=1.-ease(b,-.26+.253*u,.77+.198*u)
        falloff=.5+.5*min(1.7,abs(u))
        advance=2.073+u*.285
        turn=soft(b,advance-.24,advance+.24)
        first=gauss(b,advance,.196)
        bow=4.068+u*u*.18
        second=ease(b,bow-.359,bow+.285)
        flip=gauss(b,bow,.267)
        end=ease(b,6.29-.14*u,7.69-.12*u)
        cock=(gauss(b,1.836,.131)+gauss(b,3.794,.127))*.063
        angle=1.16*start*min(1.,.51+u)+cock-turn*2.*pi/3.-second*2.*pi/3.
        angle+=first*.122*sin(5.*u+.64)+flip*.13*cos(u*4.6-.41)
        angle+=end*2.16
        offset=first*.061*u+flip*.17*u
        lift=(first*.24-flip*.32)*cos(u*2.7)+dive*.217
        lift+=end*(.88*sin(u*2.4)-.52)
        depth=first*.297*cos(u*2.98)+flip*.679*cos(u*2.48)
        depth+=a*.391*(sin(u*2.6)+.48)-end*.526*u*u
        bend=(first*.251-flip*.611)*cos(u*1.94)+start*.168
        twist=(first*.63+flip*.84+start*.739)*sin(u*1.99+1.527)+end*1.943
        # A crest rolls down and left beyond the frame, uncovering a second window.
        shed=ease(b,6.404-.139*u,7.24-.132*u)
        lift-=3.06*shed*shed
        offset-=1.493*shed
        depth-=.66*shed
        values.append([x,angle,twist,offset,lift,depth,bend,end])
    return np.asarray(values,'f')

