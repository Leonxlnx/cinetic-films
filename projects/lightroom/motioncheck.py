"""Paired output on one clock for direct comparison. The first is on the left."""
from film import *
from proof import encoder
from score import sf,envelope,SR,TICK
RANGES=[(329,396),(1082,1159),(1836,1956),(2018,2125),(2143,2346)]
def build(ranges=RANGES,width=736,count=4,out='exam-b'):
    scene=Film(width)
    samples,sr=sf.read(ROOT/'draft-a.wav',always_2d=True,dtype='float32')
    assert sr==SR
    folder=ROOT/'research';film=folder/(out+'.mp4')
    pieces=[]
    for a,b in ranges:
        x=samples[a*TICK:b*TICK]
        pieces.append(x*envelope(len(x),(.028,.036))[:,None])
    sound=folder/(out+'.wav')
    joined=np.vstack(pieces)
    sf.write(sound,joined,SR,subtype='PCM_24')
    proc=encoder((width*2,width*9//16),film,0,len(joined)//TICK,mix=sound,crf=13)
    for a,b in ranges:
        for k in range(a,b):
            budget(ROOT)
            scene.decisions(0)
            first=scene.frame(k,count)
            scene.decisions(1)
            second=scene.frame(k,count)
            proc.stdin.write(np.concatenate([first,second],axis=1))
        print(a,b,'ready',flush=True)
    proc.stdin.close()
    if proc.wait():raise ValueError('Encode failed')
if __name__=='__main__':build()
