"""Theatrical stereo mix at 48 kHz. Keep real rests and a short natural decay."""
from common import *
import cut,score,microphone,texture
import soundfile as sf
from scipy.ndimage import maximum_filter1d,gaussian_filter1d

TARGET=-14.55
MASTER=BUILD/'mix.wav'

def balance(edit=texture.EDIT,write=True):
    if write:
        score.prepare()
        texture.steps()
    y=score.music().copy()
    fx=texture.bus(edit,write)
    if write:sf.write(BUILD/'gestures.wav',fx,SR,subtype='FLOAT')
    voice=score.voice()
    voice[:cut.UP_PLAY*SPF]*=gain(.94)
    # Brief headroom around the tangible actions. Use single stereo gain to
    # preserve the recorded width and the natural space between instruments.
    time=np.arange(len(y),dtype='f')/SPF
    env=np.zeros(len(y),'f')
    dx,sw,amp={'A':(-1.05,4.6,-.54),'B':(-2.2,3.3,-.88),'C':(-3.3,2.1,-1.76)}[edit]
    for f,offset,w in [(64,-.42,3.8),(92,-.62,5),(114,-.59,6),(319,-.57,13),
                        (720,dx,sw),(847,-.58,8),(1116,-.61,4),(1246,-.85,5.3),
                        (1287,-.84,5.4),(1405,-.51,7),(1674,-.54,4.6),
                        (2152,amp,17),(2388,-.25,8)]:
        a=max(0,round((f-4*w)*SPF));b=min(len(y),round((f+4*w)*SPF))
        env[a:b]+=offset*np.exp(-.5*((time[a:b]-f)/w)**2)
    y*=gain(env[:,None])
    result=y+voice+fx
    return result

def master():
    guard.budget(ROOT,10)
    x=balance()
    before=microphone.measure(x)
    change=TARGET-before['integrated']
    x*=gain(change)
    # A small linked trim, only if a click creates an exceptional peak.
    wanted=10**(-1.89/20)
    levels=abs(x).max(axis=1)
    reductions=np.ones(len(x),'f')
    if levels.max()>wanted:
        control=maximum_filter1d(levels,size=481)
        reductions=np.minimum(1,wanted/np.maximum(.00001,control))
        reductions=gaussian_filter1d(reductions,42)
        x*=reductions[:,None]
    after=microphone.measure(x)
    info=dict(source=before,edition=texture.EDIT,target=TARGET,bus_gain_db=round(change,3),
              maximum_trim_db=round(float(db(np.min(reductions))),3),
              printed=after,start=stamp(),channels=['L','R'],sample_frames=len(x))
    print(info,flush=True)
    guard.budget(ROOT,10)
    sf.write(MASTER,x,SR,subtype='PCM_24')
    info['sha256']=digest(MASTER)
    dump(PROOF/'mix.json',info)
    print(info['sha256'])
    return info
if __name__=='__main__':master()
