"""Independent stationary poses. No animation."""
from ink import *

def draw(c,n):
    c.start(0)
    if n==0:
        c.world('161616','31302E',lamp=(490,170,1140,760))
        c.icon('star',712,533,91,CORAL)
        c.type('Claude Code',1024,533,86,'F8F7F1',weight=490,track=-.042)
    elif n==1:
        c.world('F5F2ED','FBF9F4',lamp=(1170,385,900,730),shade=.012)
        for k,(fam,weight,space) in enumerate([('sans',452,-.04),('inter',446,-.034),('mono',410,0),('plex',400,0)]):
            c.type('Let me scrub the waveform.',X,264+174*k,64.,INK,font=fam,weight=weight,track=space)
    elif n==2:
        c.world('1F1E1F','222121',grain=.003)
        c.box(218,435,1484,184,'666567',r=20.,outline=2.6)
        c.mono('>',289,525,73,'F5F5F1')
        w=c.mono('Let me scrub the waveform.',370,525,66,'F5F5F1',align='left')
        c.rect(375+w,529,7,73,CORAL)
        c.icon('aster',250,319,37,CORAL)
        c.mono('Simmering…',316,319,49,CORAL,align='left')
    else:
        c.world('171718','312E2E')
        p=stage(yaw=-13,pitch=9,roll=-3.2,z=1.25)
        c.use(p)
        for i,s in enumerate(['function move(event) {','  const x = position(event)','  preview(x)','  if (dragging) player.seek(x)','}']):
            y=540+81*(i-3)
            if i==3:c.rect(X,y,1500,81,'273F33')
            c.mono(str(i+9),340,y+16,46,'8B8A88',align='baseline')
            c.mono(s,480,y+16,46,'E8E6E0' if i==3 else 'ACA8A3',align='baseline')
            if i==3:c.mono('+',417,y,46,'8ACD95')
        c.lens((.055,1.,590,25))
    return c.image()

if __name__=='__main__':
    c=Canvas(1280)
    pics=[draw(c,k) for k in range(4)]
    board(pics,'ink-00.jpg',2,690)
    c.gpu()
    c.release()
    print(guard.report(ROOT))

