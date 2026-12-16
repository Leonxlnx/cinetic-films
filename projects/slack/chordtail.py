"""Hear the typographic handoff under the last brass note."""
from impression import *

def ghost(q,take=1):
    if take==0:return
    if take==1:
        # The two original attacks are closer, lighter, and pitched down together.
        q.spot(2562,'The curved h lifts out of the selected artwork',speak(1,0,'small',-12),-21.42,room=.28)
        q.spot(2576,'The new h rejoins the title',speak(0,0,'small',0),-22.11,room=.33)
    elif take==2:
        q.spot(2559,'The curved h lifts out of the selected artwork',speak(1),-20.34,room=.19)
        q.spot(2572,'The new h rejoins the title',speak(0),-20.13,room=.29)
    elif take==3:
        # Softened upper partials, short answer, then the original music decay alone.
        q.spot(2560,'The curved h lifts out of the selected artwork',tongue(1,0,64.,.78,.74),-22.15,.18,room=.20)
        q.spot(2578,'The new h rejoins the title',tongue(0,0,57.,.64,.72),-22.19,-.17,room=.34)
    elif take==4:
        q.spot(2572,'The curved h lifts out of the selected artwork',speak(1),-17.24,room=.225)
        q.spot(2585,'A quiet answer under the stationary title',speak(0),-17.72,room=.305)
    elif take==5:
        q.spot(2582,'Ravi answers as the title settles',speak(1),-18.66,room=.312)
        q.spot(2595,'Mae echoes in the end chord',speak(0),-21.87,room=.41)
    elif take==6:
        q.spot(2580,'The new h rejoins the title',speak(1),-18.34,room=.206)
        q.spot(2588,'The lower note echoes in the end chord',tongue(0,0,57.,.76,.94),-19.63,-.23,room=.312)
    else:raise ValueError(take)

def test():
    guard.budget(D,10)
    path=D/'cache'/'score-a.wav'
    y,sr=sf.read(path,dtype='float32')
    r=json.loads((path.parent/'score-a-ledger.json').read_text('utf-8'))
    assert sr==SR
    a=2520*STEP
    for k in (4,5,6):
        q=Timeline();ghost(q,k)
        fx=q.sum()[a:]*db(r['mix']['applied_gain'])
        sample=fades(y[a:]+fx,35.,12.)
        sf.write(D/'cache'/f'finish-{k}.wav',sample,SR)
if __name__=='__main__':test()
