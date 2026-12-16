"""Make private inspection strips from the supplied cache only."""
from common import *
sys.path.insert(0,str(ROOT/'work/nine'))
import detail
import wave, numpy as np
def board(n,window,marks):
    p=Path('refs')
    fname=f'look-{n}'
    a,b=window
    item=detail.view(n)
    fps=item['info']['fps']
    for tag,s,t in [('wide',[(a,b,max(1,round(.2*fps)))],177),('step',marks,224)]:
        detail.sheet(n,s,width=t,cols=6 if tag=='wide' else 5,target=p/f'{fname}-{tag}.jpg')
    detail.inspect(n,marks)
    sr=24000
    y=np.load(ROOT/f'work/nine/{n}/mono.npy',mmap_mode='r')
    pcm=y[round(sr*a/fps):round(sr*b/fps)]
    with wave.open(str(p/f'{fname}.wav'),'wb') as w:
        w.setparams((1,2,sr,0,'NONE','NONE'))
        w.writeframes((np.clip(pcm,-.995,.995)*32767).astype('<i2').tobytes())
    print(n,fps,len(pcm)/sr)
if __name__=="__main__":
    for job in [('2',(0,141),[(34,46,1),(94,102,1)]),('5',(352,622),[(516,526,1),(550,560,1)]),('7',(0,209),[(60,85,1)]),('8',(0,165),[(30,40,1),(50,65,1)])]:
        board(*job)
