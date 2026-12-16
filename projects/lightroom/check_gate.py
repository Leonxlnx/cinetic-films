"""Listen to the two contact treatments in context, then the dry cues."""
from leadscore import *
def write():
    a=Mix(8.27);a.music(186.);camera(a,False);masking(a,False)
    b=Mix(8.27);b.music(186.);camera(b);masking(b)
    def pair(t,u,sfx=False):
        out=[]
        for m in [a,b]:
            y=m.sfx if sfx else m.sfx+m.song
            g=linear(-3.)
            x=y[at(t):at(u)]*g
            x*=envelope(len(x),(.024,.037))[:,None]
            out.extend([x,np.zeros((at(.226),2),'f4')])
        return np.vstack(out)
    z=np.vstack([pair(5.914,7.36),pair(6.286,6.83,True),pair(1.897,3.122),pair(2.228,2.978,True)])
    print('Gate release A/B',meter(z),'duration',len(z)/SR)
    sf.write(str(ROOT/'research/punct-ab.wav'),z,SR,subtype='PCM_24')
if __name__=='__main__':write()
