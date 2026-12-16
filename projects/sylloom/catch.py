"""Private comparison of fabric balance and return attack placement.

Read the premaster stems. The music remains identical while comparing
three small foley changes under the last reversal of the two strokes.
"""
from soundcheck import *

def compare():
    guard.budget(P,10)
    cues=json.loads((C/'effects.json').read_text('utf-8-sig'))
    cloth=next(k for k in cues if k['beat']==87.84)
    front=next(k for k in cues if k['beat']==80)
    music=sf.read(C/'music.wav',dtype='float32')[0]
    accents=sf.read(C/'effects.wav',dtype='float32')[0]
    parts=[]
    for level in (-14,-11,-8):
        y=music[sm(85.75):].copy()
        recipe=cloth['recipe'][:]
        recipe[6]=level
        take=isolated(*recipe)
        begin=cloth['start']-sm(85.75)
        mixin(y,take,begin)
        y[:500]*=ramp(500)[:,None]
        ctl=np.vstack([np.zeros((4800,2)),y])
        parts.append(ctl)
        clip=np.max(abs(take),axis=1)
        marker=int(np.argmax(clip))
        lo=marker-12*48; hi=marker+54*48
        p=locate(y,take[lo:hi],begin+lo,marker-lo,f(87.84)-f(85.75))
        print(level,p['correlation'],p['bright_correlation'],p['evidence'])
    for delay in (-.0024,0):
        i=sm(79.32)
        j=sm(82.57)
        y=music[i:j]+accents[i:j]
        t=isolated(*front['recipe'])
        offset=front['start']-i
        y[offset:offset+len(t)]-=t
        start=sm(80)+round(delay*R)-i
        y[start:start+len(t)]+=t
        y[-2000:]*=ramp(2000)[::-1,None]
        parts.append(y)
    x=np.vstack(parts)
    x*=.89/np.max(abs(x))
    sf.write(P/'study'/'catch.wav',signal.resample_poly(x,1,2,axis=0),24000)
if __name__=='__main__':compare()
