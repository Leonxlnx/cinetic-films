"""Variable greetings for the mailing room. 60 first names across 1,200 fictional guests.
Only the people in the foreground need full-size vector tracking."""
from jobs import *
greets=[k[0].split()[0] for k in contacts]+'''Zoe Rumi Ava Jae May Carl Ravi Leila Noah Ezra Willa Uma Kim Neal Jan Luca
Raj Otto Lily Sora Dita Ela Romy Ethan Phil Ines Max Casey Zoe Kay Alex Hana Jude Lila
Bea Rose Tess Li Sam Ben Ari Lynn Kim Jade Ida Lian Jay Tom Pia Leon Sky Dean'''.split()
def cropbox():
    # Keep a clean margin around the low-pass taps.
    v=greets[:60]
    v[8]='Kira';v[20]='Bo'
    assert len(set(v))==60,(len(v),len(set(v)))
    for i,k in enumerate(v[:8]):assert contacts[i][0].startswith(k+' ')
    dim=(400,80)
    top=np.zeros((dim[1]*8,dim[0]*8,4),'uint8')
    center=6
    def draw(c):
        for i,k in enumerate(v):
            x=(i%8+.5)*dim[0]
            y=(i//8+.5)*dim[1]
            with save(c):
                c.translate(x,y)
                c.scale(.537,.537)
                s='You’re invited, '+k
                q=place(s,0.,0.,73,501,-.018)
                idx=next(g for g in q.clusters if g.text==',')
                assert q.ink[2]<350.
                c.translate(0,26.252-q.baseline)
                c.save()
                c.clipRect(xy(-380,-64,402+idx.ink[0],128))
                c.drawPath(q.path,ink(0x0A0C15))
                c.restore()
                c.clipRect(xy(22+idx.ink[0],-64,350,128))
                shade=contacts[i%8][2]
                c.drawPath(q.path,ink(tint(0,shade,.818)))
        for j in range(len(v),64):
            x=(j%8+.5)*dim[0]
            y=(j//8+.5)*dim[1]
            with save(c):
                c.translate(x,y)
                c.scale(.537,.537)
                write(c,'You’re invited',0.,0.,73,501,-.018,INTER,i=0x0a0c15)
    top=sample(draw,dim[0]*8,dim[1]*8,2)
    top=cv.resize(top,(dim[0]*8,dim[1]*8),interpolation=cv.INTER_AREA)
    texture("editions",top)
    print(v)
if __name__=='__main__':cropbox()
