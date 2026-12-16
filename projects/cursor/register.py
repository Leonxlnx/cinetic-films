from intro import *
from firstpaint import SX,SY
def direct(c,x0,y0,base,glint=.27,s=1.):
    for suffix,a in [('',1.),('-shine',glint)]:
        tex=image('assets/'+base+suffix+'.png').makeRasterImage()
        paste(c,tex,x0-SX*.5*s,y0-SY*.5*s,SX*s,SY*s,a)
    TITLE.stamp(c,(x0-HEAD.cx*HEADSIZE*s,y0-HEAD.cy*HEADSIZE*s),HEADSIZE*s,PAPER,part=HEAD)
def board():
    b=Board(1410,ratio=.655)
    c=b.c
    for j,key in enumerate(('letterpress','letterpress-alt')):
        y=310.+616.*j
        direct(c,X,y,key,.31,s=1.611)
        arrow(c,Spot(X+653.,y+123.,4.,2.12))
    b.save('proofs/presses.jpg',98)
if __name__=="__main__":board()
