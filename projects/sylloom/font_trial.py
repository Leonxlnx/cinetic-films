"""Download open type candidates for the private contact sheet."""
from lettering import *
import requests,hashlib
D=P/'study'
OPTIONS=dict(instrumentsans='InstrumentSans[wdth,wght].ttf',onest='Onest[wght].ttf',schibstedgrotesk='SchibstedGrotesk[wght].ttf',dmsans='DMSans[opsz,wght].ttf',plusjakartasans='PlusJakartaSans[wght].ttf')
def fetch():
    s=requests.Session()
    for family,binary in OPTIONS.items():
        for fn,to in [('OFL.txt',family+'-OFL.txt'),(binary,family+'.ttf')]:
            dst=D/to
            if dst.exists(): continue
            r=s.get('https://raw.githubusercontent.com/google/fonts/main/ofl/'+family+'/'+fn,timeout=24)
            r.raise_for_status()
            assert len(r.content)>2500
            dst.write_bytes(r.content)
            print(to,len(r.content),hashlib.sha256(r.content).hexdigest(),flush=True)
def board():
    surf=sk.Surface(1920,1140)
    c=surf.getCanvas()
    c.clear(color('f3f2ef'))
    for i,f in enumerate(OPTIONS):
        y=i*228+114
        name=D/(f+'.ttf')
        c.drawRect(sk.Rect.MakeXYWH(0,y-114,800,228),ink('1d1424'))
        say(c,'Play it again',400,y-10,113,'fdfbf4',472,-.035,name=name)
        say(c,f,400,y+79,26,'d6b8eb',495,-.008,name=name)
        say(c,'Sylloom',1015,y-10,91,'2b1835',574,-.052,name=name)
        say(c,'Kick    Clap    Hold   +½ beat',1500,y-54,39,'292326',501,-.018,name=name)
        v=say(c,'to the beat of your music.',1517,y+28,59,'411291',472,-.028,name=name)
        print(f,'width',v.w,'full BBox',box(v.full),flush=True)
    surf.makeImageSnapshot().save(str(D/'font-trial.png'),sk.kPNG)
if __name__=='__main__': fetch();board()
