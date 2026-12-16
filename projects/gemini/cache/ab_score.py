from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(D))
from score import *
from strike import landmarks
import music
def section(a,b,trial):
    n=samples(b-a)
    hitlist={act:t for group,act,t,exact in landmarks() if not exact and group in ('input seam','answer seam','row midpoint')}
    class Piece(Score):
        def take(self,name,sec,action,*args,**kw):
            if a-.58<sec<b+.35:
                if trial and action in hitlist:
                    when=hitlist[action]
                    if trial==2 and action.startswith('Time, act'):
                        i=int(action[-1])
                        when=hitlist[action[:-1]+'1']+(i-1)*.211
                    sec=when
                super().take(name,sec-a,action,*args,**kw)
    s=Piece(b-a)
    music.request(s)
    music.sorting(s)
    music.receipt(s)
    fx=s.effects.copy();r=shape(s.room,7170,'lowpass')
    for d,g in [(.018,.73),(.051,.56),(.082,.42),(.136,.17)]:add(fx,r,samples(d),g)
    return fx
class Bed:
    seconds=45.2
    def music_at(self,from_s,offset,duration,levels,**kw):
        self.pos=from_s
        self.curve=levels
musicFile=Bed()
music.band(musicFile)
b0,b1=zip(*musicFile.curve)
versions=[[],[],[]]
for a,b in [(9.55,10.75),(16.65,20.15)]:
    bed=np.zeros((samples(b-a),2),dtype='f4')
    n=samples(b-a)
    g=db(np.interp(a+np.arange(n)/FS,b0,b1).astype('f4'))
    for i,buf in enumerate(versions):
        x=section(a,b,i)
        y=fade(x+bed[:n]*g[:,None],.04,.1)
        buf.extend([y,np.zeros((samples(.225),2),dtype='f4')])
loud=max(np.max(np.abs(np.vstack(x))) for x in versions)
for i,s in enumerate(versions):
    y=np.vstack(s)*(.84/loud)
    sf.write(D/'cache'/f'dry-{i}.wav',y,33000)
    print(i,y.shape,loud,flush=True)

