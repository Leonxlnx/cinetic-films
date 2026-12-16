"""Short assembly rehearsal and contact comparison centered on the ice."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import master as app
from camera import *
import sequence
from dataclasses import replace
folder=C/'hinge'
folder.mkdir(exist_ok=True)
original=sequence.glazed
def trial(studio,b):
    s=original(studio,b)
    if -7.<b<-2.9:
        w=soft(b,-7.,-4.9)*soft(b,-2.9,-3.45)
        for i,k in enumerate(s.glyphs):
            x,y,z=k.pos
            s.glyphs[i]=replace(k,pos=(x,y-.087*w,z))
    return s
if __name__=='__main__':
    seq=Native(960)
    # Proxy settings use the production shutter and exactly half the aperture.
    parts=[];count=0
    for i,func in enumerate((original,trial),1):
        p=folder/f'part{i:02}.mp4'
        parts.append(p)
        stream=encode(p,960,540)
        sequence.glazed=func
        try:
            for f in [815,830,846,867,874,883,888,897,906,915,922,932]:
                guard.budget(C,10)
                raw=seq.frame(f)
                stream.stdin.write(raw)
                count+=1
                px=np.frombuffer(raw,'u1').reshape(540,960,3)[::-1,:,::-1]
                cv.imwrite(str(folder/f'{f}_{i}.jpg'),px,[1,95])
        finally:
            stream.stdin.close()
            if stream.wait():raise OSError(p)
        print(app.check_video(p,12,960),flush=True)
    test=folder/'candidate.mp4'
    print('PTS',app.mux(folder,parts,C/'master'/'score.wav',test,count,960))
    print(app.probe(test))
    imgs=[]
    for f in (846,867,874,888,906,915):
        a,b=[cv.resize(cv.imread(str(folder/f'{f}_{j}.jpg')),(576,324),interpolation=cv.INTER_AREA) for j in (1,2)]
        imgs.append(np.hstack([a,b]))
    cv.imwrite(str(F/'contact-check.jpg'),np.vstack(imgs),[1,96])

