"""Effects edit. Contacts are frame positions on the same timeline as picture."""
from air import *

@dataclass(frozen=True)
class Event:
    frame:int
    action:str
    clip:Sound
    group:str
    length:int=144
    before:int=22
    @property
    def at(self):return self.frame*F

class CueTrack:
    def __init__(self):
        self.items=[]
    def add(self,frame,action,clip,level,category,*,length=144,before=22):
        assert isinstance(frame,int) and 0<=frame<2700
        assert not any(e.frame==frame for e in self.items),frame
        self.items.append(Event(frame,action,clip.to(level),category,length,before))
    def sorted(self):return sorted(self.items,key=lambda x:x.frame)
    def mix(self,n=N,focus=None):
        out=np.zeros((n,2),'float32')
        for ev in self.items:
            if focus is not None and ev.group!=focus:continue
            ev.clip.place(out,ev.at)
        return out

def opening_fx(tr,style='c',broad=True):
    tr.add(7,'Grok Bot comes into focus.',
           address(style,62.,5,True,.118,7,-17.),-10.1,'bot')
    tr.add(143,'Slack settles into the introduction.',
           compact_voice('c',15,74).pan(.14),-13.6,'type',length=97)
    tr.add(164,'The reply separator extends across the thread.',
           line_pass(),-15.5,'width',length=233)
    for k,(frame,note,text) in enumerate([
        (241,74,'Maya suggests Thursday.'),(277,70,'Eli proposes Friday.'),
        (327,76,'Maya adds the hour.'),(379,67,'Eli agrees.')]):
        sound=compact_voice(style,9+k,note,1-2*(k%2)).pan((-.14,.055,-.065,.11)[k])
        tr.add(frame,text,sound,(-10.2,-11.2,-10.6,-9.6)[k],'thread',length=116)
    tr.add(449,'The Grok Bot name clears inside the mention.',
           split() if broad else call_rush(),-7.5,'width',length=312,before=258)
    tr.add(477,'The @ clears the name and the thread recedes.',
           connect() if broad else call_lock(),-11.65,'width',length=215,before=51)
    tr.add(516,'The mention reaches its working text size.',
           address(style,69.,7,True,.079,5,-17.),-8.8,'bot',length=184)
    # One short line of physical input replaces literal per-character typing.
    phrase=layers(soft_key(0,.60),soft_key(5,.56).offset(.058).level(-4.8),
                  soft_key(12,.50).offset(.211).level(-2.6))
    tr.add(548,'The question begins beside the tag.',phrase.pan(.1),-13.1,'type',length=287)
    tr.add(664,'The launch question is submitted.',
           layers(soft_key(17,.45,72.,-13.),nudge(242.).level(-10.)).pan(.092),
           -8.65,'type',length=111)
    return tr

def trials():
    src,_=sf.read(AUD/'score-a.wav',frames=duration(11.9),dtype='float32')
    for style in 'bc':
        tr=opening_fx(CueTrack(),style,True)
        y=tr.mix(n=len(src))
        monitor=src+y*np.float32(gain(-3.21))
        monitor*=trim_env(len(monitor),0,duration(.42))[:,None]
        monitor/=max(1.,np.max(np.abs(monitor))/.90)
        print(style,'events',len(tr.items),'fx',round(energy(y),2),'music',round(energy(src),2))
        sf.write(AUD/('try-'+style+'.wav'),monitor,R,'PCM_24')
        sf.write(AUD/('try-'+style+'-solo.wav'),y,R,'PCM_24')
if __name__=='__main__':
    guard.budget(P,10)
    for name in sys.argv[1:]:globals()[name]()
