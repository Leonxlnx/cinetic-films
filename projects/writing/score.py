from sound import *
from voice import voice
def point(m,t,index,pan,level=-7.55,rate=1.,label='Full stop'):
    m.cue(t,label,f'dot{index}.wav',0.,.713,level,sync=.002,speed=rate,pan=pan,fade=(.0004,.043))
def flex(m,offset=0):
    def cue(t,*args,**kwargs):m.cue(t+offset,*args,**kwargs)
    for i,(time,pan)in enumerate([(.75,.35),(3.75,.28),(6.,.38)]):
        name=['Friday','5 PM','Studio B'][i]
        direction=[1.,-.7,1.][i]
        cue(time-.13,name+' lifts off the baseline','ink.wav',.12,.86,-19.5,.356,[1.09,.77,.93][i],hp=42,pan=(-.26*direction,.46*direction))
        cue(time-.14,'Edge of the paper','turn.mp3',.01,.57,-13.7,.215,[.78,.93,1.03][i],hp=220,lp=8170,pan=(-.39*direction,.42*direction))
        cue(time,name+' takes focus','press.wav',0.,.92,-19.1,.024,1.,hp=36,pan=-.08)
        point(m,time+offset,i,pan,label=name+' punctuation')
    cue(3.13,'Pressure returns to the note','fold.mp3',.434,.56,-16.2,.145,.84,hp=102,lp=5100,pan=(-.12,.28))
    cue(5.245,'On to the last line','fold.mp3',2.91,.713,-16.2,.415,1.35,hp=98,lp=5300,pan=(.37,-.28))
    cue(8.15,'Flattening back into type','ink.wav',.098,.81,-23.1,.345,.57,hp=75,pan=(.31,-.27),reverse=True)
def proof(key='p1',other=False):
    voice()
    m=Mix(540)
    if other:m.cue(0.,'Alternative strings','eff.mp3',340.27,9.12,-4.3,fade=(.036,.35),role='music')
    else:m.cue(0.,'The first bass phrase','lfm5.mp3',23.2544,9.12,-4.3,fade=(.008,.35),role='music')
    flex(m)
    dest=C/(key+'-mix.wav')
    m.finish(dest,V/(key+'-cues.json'))
    return dest
if __name__=='__main__':proof(*sys.argv[1:])
