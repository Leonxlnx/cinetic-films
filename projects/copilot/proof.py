"""Preview the second physical contact and compare the same cue in context."""
from register import *
from export import encoder
from pin import excerpt
import subprocess as sp


def run(which,first,stop,style=0,width=960,samples=3,scale=1.):
    st=Stage(Device(width,scale))
    path=ROOT/f'{which}.mp4'
    proc=encoder(st.viewport,path,0,stop-first,mix='pin-a.wav',crf=14)
    start=time.monotonic()
    try:
        for i,k in enumerate(range(first,stop)):
            budget(ROOT)
            q=k-PRESS
            n=samples if -53<q<-28 or 6<q<22 or 27<q<160 or 309<q<385 else 1
            if -3<=q<3:n=2
            def shot(t,tm):
                sub=t*60.
                if q==0:sub=min(sub,float(q+PRESS))
                if style>=2:
                    from transfer import contact
                    contact(st,sub,style)
                else:expose(st,sub,style)
            pic=st.lens.output(shot,k/60.,n,.535)
            proc.stdin.write(pic)
            if i%60==0:print(k,'of',stop,round((i+1)/(time.monotonic()-start),2),'fps',flush=True)
    finally:
        proc.stdin.close()
        if proc.wait():raise ValueError('Encode failed')
    print(path,round(time.monotonic()-start,1),'sec',flush=True)


def compare():
    sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-i',str(ROOT/'press-a.mp4'),
          '-i',str(ROOT/'pin-b.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac',
          '-b:a','256k','-movflags','+faststart',str(ROOT/'press-b.mp4')],check=True)
if __name__=='__main__':
    excerpt(tag='pin-a')
    run('press-d',FIRST,LAST,style=3,scale=1.5,samples=4)
