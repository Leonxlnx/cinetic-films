"""Short private sound design comparisons. No picture or movie output."""
from common import *
import mix,texture,score
import soundfile as sf
def brief():
    keys=[]
    show=[]
    blank=np.zeros((round(.25*SR),2),'f')
    for edit in 'ABC':
        x=mix.balance(edit,False)*gain(-2.69)
        for out,a,b in [(keys,658,791),(show,2115,2325)]:
            v=x[a*SPF:b*SPF]
            print(edit,a,'peak',texture.peak_db(v),'rms',round(float(db(rms(v))),2),flush=True)
            out.extend((texture.edge(v,960,2304),blank))
    sf.write(RESEARCH/'variant-key.wav',np.concatenate(keys),SR,subtype='PCM_24')
    sf.write(RESEARCH/'variant-show.wav',np.concatenate(show),SR,subtype='PCM_24')
if __name__=='__main__':brief()
