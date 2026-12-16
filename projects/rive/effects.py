"""A foley instrument tuned to the song.

Recorded rubber reeds provide the low voice. Recorded flutter and cassette
mechanics add definition above the bass. A light, original pitched layer bends
out of the notes in Coming Home. The active source is dry during the two
frequency demonstrations. Times are film frames unless explicitly in seconds.
"""
from music import *
from dataclasses import dataclass
from functools import lru_cache as memo
from fractions import Fraction

@dataclass(frozen=True)
class Take:
    wave: np.ndarray
    attack: int=0
    sources:tuple=()
    @property
    def length(self):return len(self.wave)
    @property
    def seconds(self):return len(self.wave)/FS
    def balance(self,level=0,pan=0):
        mult=float(g(level-peak(self.wave)))
        scale=np.array([math.cos((1+pan)*np.pi/4),math.sin((1+pan)*np.pi/4)],'f')*math.sqrt(2)
        return Take(self.wave*mult*scale,self.attack,self.sources)
    def later(self,seconds):
        return Take(self.wave,self.attack-J(seconds),self.sources)
    def reverse(self):
        return Take(self.wave[::-1],self.length-self.attack-1,self.sources)
    def texture(self,roll=None,push=None):
        data=self.wave
        if roll:data=cutoff(data,*roll)
        if push:data=peak_band(data,*push)
        return Take(data,self.attack,self.sources)
    def trail(self,times,levels):
        tail=max(0,J(max(times)))
        b=np.zeros((self.length+tail,2),'f')
        for i,(t,l) in enumerate(zip([0]+list(times),[0]+list(levels))):
            start=J(t)
            b[start:start+self.length]+=self.wave[:,::-1 if i%2 else 1]*float(g(l))
        return Take(b,self.attack,self.sources)
def lay(bus,wave,start):
    a=max(0,start)
    b=min(len(bus),len(wave)+start)
    if a>=b:return
    bus[a:b]+=wave[a-start:b-start]
def pair(*takes):
    attack=max([0]+[k.attack for k in takes])
    length=attack+max(k.length-k.attack for k in takes)
    y=np.zeros((length,2),np.float32)
    for k in takes:lay(y,k.wave,attack-k.attack)
    refs=tuple(j for k in takes for j in k.sources)
    return Take(y,attack,refs)
@memo(5)
def track(title):
    return pcm(M/(title+'.mp3'),FS)
def put(source,onset,length,rate=1,pre=.003,post=.018,hp=85,lp=13900):
    """Render a recorded attack with a measured onset and known resampling ratio."""
    wav=track(source)
    rr=Fraction(float(rate)).limit_denominator(240)
    begin=J(onset-pre);end=J(onset+length)
    x=wav[begin:end]
    w=signal.resample_poly(x,rr.denominator,rr.numerator).astype('f')
    k=round((J(onset)-begin)/float(rr))
    z=cutoff(w,(hp,lp),'bandpass')
    z=fade(z[:,None],max(.0003,k/FS*.92),min(len(w)/FS*.52,post))
    return Take(np.tile(z,(1,2)),k,((source,onset,length,float(rr)),))
def rubber(onset,note,dur=.29):
    return put('flick',onset,dur,note/100.8,hp=66,lp=6400)
def bell(base,top,length=.21,decay=18,glide=56,ratio=1.94,amount=.22):
    t=np.arange(J(length),dtype='f')/FS
    p=2*np.pi*(t*base-(top-base)*np.expm1(-glide*t)/glide)
    a=np.exp(-decay*t)
    y=(np.sin(p+.14)+amount*np.sin(p*ratio+.03)*a+.14*np.sin(p*3.13*(1.001-.012*a))*a**1.64)*a
    w=fade(y[:,None].astype('f'),.00085,min(.034,length*.42))
    return Take(np.tile(w,(1,2)),0,(('original bell',base,top,length),))
def spark(freq=658,d=.143):
    return bell(freq,freq*2.35,d,46,99,3.54,.32)
def cushion(note=111):
    return bell(note,493,.167,28,73,3.631,.3)
def latch(onset,rate=1.26):
    return put('button',onset,.118,rate,pre=.0038,post=.021,hp=134,lp=12500)
def tap(onset,rate=1.78):
    return put('flutter',onset,.135,rate,pre=.0034,hp=155,lp=11800)
def bow(start,end,at=.24,attack=.011):
    """A brush of 3 tuned partials, sampled across a single eased gesture."""
    t=np.arange(J(at),dtype='f')/FS
    blend=np.exp(np.linspace(np.log(start),np.log(end),len(t)))
    phase=2*np.pi/FS*np.cumsum(blend)
    a=np.sin(np.linspace(0,np.pi,len(t)))**1.45
    l=np.sin(phase)+.16*np.sin(phase*1.995)+.098*np.sin(phase*2.991)
    r=np.sin(phase)+.16*np.sin(phase*2.005)+.091*np.sin(phase*3.006)
    wave=fade((a[:,None]*np.column_stack([l,r])).astype('f'),attack,.019)
    return Take(wave,J(at*.64),(('original glide',start,end,at),))
def lip(onset,rate=1.74,d=.152):
    return put('elastic',onset,d,rate,pre=.0025,hp=140,lp=10200)
def slip(onset,rate=.81,d=.204):
    return put('breeze',onset,d,rate,pre=.004,hp=322,lp=10900)
def designed(style='A'):
    rows=[]
    def cue(n,action,level,pan,duckdb,*parts):
        t=pair(*parts).balance(level,pan)
        rows.append((n,action,t,duckdb))
    # A tactile accent can precede a drum, complete one, or answer it.
    cue(5,'The play surface compresses before opening',-15.5,0,.4,
         tap(.0975,1.04).balance(-2),cushion(133).balance(-4))
    cue(69,'The play sign finds the counter in play',-13.35,-.245,.85,
         rubber(.1385,174.6).balance(-.6),spark(698).balance(-6.5),latch(7.266,2.65).balance(-2))
    cue(151,'The camera enters the triangular counter',-16.2,-.12,.55,
         slip(4.672,1.12,.13).balance(-1),bow(493,174.6,.24).balance(-7),bell(174.6,352,.18,21).balance(-4))
    cue(227,'The folded edge crosses the Rive title',-17.5,.15,.57,
         slip(21.8305,1.231,.246).balance(-2),bell(698,439,.12,33,61).balance(-7))
    cue(326,'The cursor presses the split in interactive',-13.1,-.12,1.,
         lip(13.2535,1.9).balance(-3.7),tap(.2975,1.36).balance(-.5),
         rubber(4.0385,130.81).balance(-2.2),bow(392,698,.185).balance(-10).later(.048))
    cue(457,'The cursor picks up the right control point',-16.3,.24,.8,
         tap(.849,2.33).balance(-.6),spark(1308,.115).balance(-5.1),
         bow(523,658,.26).balance(-11).later(.181))
    # Two short clusters pass the exact animation keys at 8, 10, 15 and 18.
    steps=[]
    times=np.arange(558,625);unit=(times-558)/66
    current=24*unit**2*(3-2*unit)
    for j,k in enumerate([8,10,15,18,24]):
        ofs=int(np.argmin(np.abs(current-k)))+558-584
        body=tap([.0975,.5685,.849,1.339,.2975][j],2.42-j*.148).balance(-1)
        ch=spark([1046,1318,1318,1046,784][j],.092).balance(-5.5)
        steps.append(pair(body,ch).balance(-j*1.28,-.35+.7*j/4).later(ofs/60))
    cue(584,'The scrubber reaches the first keyed shoulder',-16,0,.5,*steps)
    cue(697,'The pointer bottoms out on the play button',-10.6,.063,1.34,
         latch(3.663,.94).balance(-2),rubber(2.199,130.8).balance(-1.6),
         cushion(87.3).balance(-1),spark(880).balance(-7.3))
    cue(809,'The Hover output catches the connector',-17.4,-.37,.6,
         tap(.0975,1.54).balance(-3),spark(784).balance(-6.3))
    cue(864,'The blue transition seats in Press',-15.6,.33,1.16,
         slip(23.4775,1.49,.195).reverse().balance(-5.8),
         tap(.849,1.74).balance(-1.5),spark(1046).balance(-5.3),
         bell(523.25,392,.18,21,71).balance(-6).trail([.087],[-10]))
    cue(1003,'Press fires in the staged control',-13.2,.073,.96,
         latch(1.1415,1.78).balance(-1),rubber(29.594,164.81,.16).balance(-3.1),
         bell(329.6,89,.205,23,48).balance(-4.2))
    cue(1155,'The two pause stems lock into the double t',-14.84,.24,.64,
         tap(1.339,1.73).balance(-2),tap(.5685,2.33).balance(-4.5).later(.047),
         spark(987.8,.115).balance(-8))
    cue(1329,'The app bass property is selected',-14.7,.26,.88,
         tap(.849,2.18).balance(-3),cushion(98).balance(-4),
         lip(20.372,2.64,.191).reverse().balance(-8))
    # No extra hits in the low and high auditions. The host signal is exposed.
    cue(STOP,'The pause command cuts the song',-8.6,.055,1.37,
         latch(6.8795,.944).balance(-1.2),cushion(111).balance(-5.7))
    cue(PLAY,'The play command releases the next downbeat',-10.55,.064,1.7,
         latch(9.114,1.21).balance(-1.2),lip(33.9555,2.2).balance(-6.2),
         bell(174.6,392,.137,31).balance(-5.5))
    cue(2091,'The left face opens to fill the screen',-15.55,-.16,.83,
         slip(13.377,1.27,.361).balance(-2),bow(329.6,87.3,.22).balance(-4))
    cue(2244,'The transition lands in the playing state',-16.3,.24,.82,
         latch(7.266,2.65).balance(-2.3),spark(1046,.15).balance(-4.3))
    cue(2322,'The full surface resolves into the file extension',-13.9,.05,.97,
         lip(20.372,1.53,.152).balance(-4.6),rubber(.1385,164.8,.209).balance(-2.8),
         bell(659.25,522,.236,25).balance(-6.4))
    cue(2519,'The final chord opens the .riv extension',-12.6,0,.87,
         tap(.2975,1.14).balance(-1.5),bell(261.6,260,.39,11,45).balance(-6),
         slip(4.672,1.57,.108).balance(-2.2,-.1),
         rubber(29.594,130.81,.243).balance(-1.8),
         bell(784,980,.48,10,51,2.03,.095).balance(-10,-.24).later(.01).trail([.093,.165],[-8,-15]))
    return rows
def position(bus,rows):
    for frame,action,t,duckdb in rows:
        lay(bus,t.wave,F(frame)-t.attack)
    return bus
def cue_gain(rows):
    wave=np.zeros(LEN,'f')
    for f,action,t,duck in rows:
        center=F(f)
        start=max(0,center-J(.022));end=min(LEN,center+J(.132))
        segment=wave[start:end]
        a=np.concatenate([np.linspace(0,1,center-start),np.ones(J(.018)),np.linspace(1,0,end-center-J(.018))])
        segment[:]=np.maximum(segment,duck*(np.sin(a*np.pi/2)**2))
    return g(-wave)[:,None].astype('f')
def document(rows):
    save(N/'foley-timeline.json',[dict(frame=f,action=act,sources=t.sources,
          pre_samples=t.attack,length_samples=t.length,peak=round(peak(t.wave),3),reduction=duck)
          for f,act,t,duck in rows])
    save(D/'cues.json',[dict(frame=f,action=act) for f,act,t,d in rows])
def sfx():
    rows=designed()
    document(rows)
    bus=position(np.zeros((LEN,2),'f'),rows)
    sf.write(M/'instrument.wav',bus,FS,subtype='FLOAT')
    clips=[]
    for f,act,t,db0 in rows:
        print(f,'%.1f'%peak(t.wave),'ms',round(t.attack/48,2),'start',round((F(f)-t.attack)/FS,4),act)
        clips.extend([t.wave,np.zeros((J(.23),2),'f')])
    excerpt(np.concatenate(clips),'instrument.wav',d=20)
if __name__=='__main__':sfx()
