"""The answer is typed. The next question is carried by a single point."""
from ledger import *
from conversation import TYPE_SIZE,LEFT,KERN,stream,hit,text_at
from harvest import RUN,SUM,SOURCE,ANCHOR,INPUT,SCALE
from clockwork import FPS
import crossing
import chat
ENTER=1274
READY=23.252
BOARD=24.088
END=(1025.,1337.,1.52)
K0=[(1204,' '),(1209,'='),(1212,' '),(1216,'2'),(1222,'5'),(1226,'.')]
K1=[(1296,'Can '),(1301,'you '),(1306,'make')]
K2=[(1312,'one '),(1318,'square ')]
K3=[(1324,'instead?')]
LINE_1=''.join(v for _,v in K1)
LINE_2=''.join(v for _,v in K2)
LINE_3=''.join(v for _,v in K3)
assert LINE_1+' '+LINE_2+LINE_3==chat.THINK
assert RUN+''.join(v for _,v in K0)==chat.REPLY
START=LEFT+width(LINE_2,TYPE_SIZE,'Semibold',KERN)+TYPE_SIZE*KERN
TOP=-124.
BEND=15.
QUESTION=START+width(LINE_3[:-1],TYPE_SIZE,'Text',KERN)+TYPE_SIZE*KERN
def dot_box():
    x,y,k=END
    a=x+(QUESTION+482.5*TYPE_SIZE/2048.-SOURCE)*k
    b=y+(BEND-472.+(.349-122./2048.)*TYPE_SIZE)*k
    size=k*TYPE_SIZE*272.5/2048.
    return a,b,size
DOT=dot_box()
def view(t):
    return hermite(t,[
        (SUM,960.,540.,SCALE),
        (19.993,960.,540.,SCALE),
        (20.132,924.,537.,6.475),
        (20.259,992.,535.,4.083),
        (20.416,1116.,538.,2.74),
        (20.608,1122.,540.,2.526),
        (21.042,1112.,540.,2.507),
        (21.214,1045.,564.,2.116),
        (21.406,675.,841.,1.013),
        (21.575,488.,944.,.814),
        (21.759,566.,996.,.902),
        (22.122,933.,1283.,1.414),
        (22.367,*END),
        (READY,*END)])
def assistant(c,t):
    if hit(t)<K1[0][0]-5:return
    chat.symbol(c,171.,TOP,207.)
    stream(c,t,LEFT,TOP,K1)
    stream(c,t,LEFT,BEND,K2,weight='Semibold')
    stream(c,t,START,BEND,K3)
def prompt(c,t):
    c.clear(color(chat.WEB))
    x,y,z=view(t)
    frame(c,x,y,z,ANCHOR)
    f=hit(t)
    sent=f>=ENTER
    write=RUN+text_at(f,K0)
    caret=1. if 1198<=f<1257 else 0.
    if y-106.*z<1210.:
        chat.field(c,'' if sent else write,True,caret,.0,False,True,chat.shadow(y,z))
    if sent and t<22.241:
        slide=ease(f+max(-.49,min(.49,FPS*t-f)),ENTER,1296.,1.437)
        x=mix(INPUT,1960.,slide)
        y=mix(472.,-494.,slide)-438.*ramp(t,21.417,21.86)
        w=width(chat.REPLY,63.,'Text',-.017)+118.
        rr(c,x-59.,y-64.,w,129.,63.,0xEFEFEF,ramp(slide,.03,.44))
        chat.word(c,chat.REPLY,x,y,False)
    assistant(c,t)
    c.restore()
def leave(c,t):
    # The words and the hook travel with the camera. The point that was
    # their punctuation stays in the room and takes the shape of the problem.
    z=ease(t,READY,23.901,1.68)
    upper=ease(t,READY,23.717,1.558)
    frame(c,END[0]-1998.*z,END[1]-118.*z,END[2],ANCHOR)
    xf(c,-71.*upper,-396.*upper)
    chat.symbol(c,171.,TOP,207.)
    txt(c,LINE_1,LEFT,TOP,TYPE_SIZE,chat.TYPE,'Text',KERN,0.)
    c.restore()
    txt(c,LINE_2,LEFT,BEND,TYPE_SIZE,chat.TYPE,'Semibold',KERN,0.)
    txt(c,LINE_3[:-1],START,BEND,TYPE_SIZE,chat.TYPE,'Text',KERN,0.)
    rectclip(c,QUESTION,BEND-.55*TYPE_SIZE,TYPE_SIZE,BEND*0.+.717*TYPE_SIZE)
    txt(c,'?',QUESTION,BEND,TYPE_SIZE,chat.TYPE,'Text',KERN,0.)
    c.restore();c.restore()
def emphasis(c,t):
    # The emphasized phrase is held as the rest of the line retracts.
    # It then shares a baseline with the incoming equation.
    top=ease(t,READY,23.592,1.723)
    if top<1.:
        frame(c,END[0],END[1]-1124.*top,END[2],ANCHOR)
        chat.symbol(c,171.,TOP,207.)
        txt(c,LINE_1,LEFT,TOP,TYPE_SIZE,chat.TYPE,'Text',KERN,0.)
        c.restore()
    move=ease(t,READY,23.632,1.731)
    away=ease(t,23.661,24.073,1.68)
    x=END[0]+(LEFT-SOURCE)*END[2]
    y=END[1]+(BEND-472.)*END[2]
    x=mix(x,97.,move);y=mix(y,537.,move)-719.*away
    z=mix(TYPE_SIZE*END[2],163.2,move)
    txt(c,LINE_2,x,y,z,chat.TYPE,'Semibold',KERN,0.)
    leave=ease(t,READY,23.508,1.671)
    if leave<1.:
        frame(c,x,y,z/TYPE_SIZE,(LEFT,BEND))
        rectclip(c,START,BEND-.483*TYPE_SIZE,942.,1.02*TYPE_SIZE)
        c.translate(0.,-123.*leave)
        txt(c,LINE_3[:-1],START,BEND,TYPE_SIZE,chat.TYPE,'Text',KERN,0.)
        rectclip(c,QUESTION,BEND-.55*TYPE_SIZE,TYPE_SIZE,.717*TYPE_SIZE)
        txt(c,'?',QUESTION,BEND,TYPE_SIZE,chat.TYPE,'Text',KERN,0.)
        c.restore();c.restore();c.restore()
def aperture_board(c,t,style=0):
    q=t-24.
    target_x,target_y,u,theta=crossing.point(q)
    dx,dy,d=DOT
    a=ease(t,READY,23.741,1.933)
    b=ease(t,23.321,23.806,1.87)
    x=mix(dx,target_x,a)
    y=mix(dy,target_y,a)
    size=mix(d,u*7.,b)
    radius=size*.5*(1.-ramp(t,23.341,23.663))
    xf(c,x-.5*size,y-.5*size)
    # Release the outer half of the border before dropping the clipping
    # path. The corner radius has already reached zero by that point.
    if b<1.:
        margin=.00568*size*ramp(t,23.591,23.749)
        box(c,-margin,-margin,size+2.*margin,size+2.*margin,radius)
    under=1.-ramp(t,23.561,23.681)
    if under>0.:square(c,0.,0.,size,chat.TYPE,under)
    onset=ramp(t,23.412,23.556)
    if onset>.0004:
        layer(c,onset)
        h=size/7.
        ready=1. if style else arrival(t,23.563,23.835,2.533)
        register(c,h,.0,.0,.0,q*1.263,.0,0,ready,1.,1.)
        width_=1.-ease(t,23.423,23.714,1.491)
        if not style and width_>0.:
            square(c,0.,0.,3.*h*width_,chat.TYPE)
            square(c,size-4.*h*width_,size-4.*h*width_,4.*h*width_,chat.TYPE)
        elif style==1 and width_>.001:
            q0=width_*6.*h;q1=width_*8.*h
            for i,(d,s) in enumerate([(q0,3.*h),(q1,4.*h)]):
                if i:xf(c,size,size,1.,180.)
                else:c.save()
                c.clipRect(rect(0.,0.,s,s))
                c.drawPath(polygon([(0.,0.),(d,0.),(0.,d)]),paint(chat.TYPE))
                c.restore()
        c.restore()
    c.restore()
def return_to(c,t,style=1):
    c.clear(color(tint(chat.WEB,PAPER,ramp(t,READY,23.691))))
    if t<23.84:aperture_board(c,t,style)
    else:crossing.turn(c,t-24.)
    if style:emphasis(c,t)
    elif t<23.87:leave(c,t)
