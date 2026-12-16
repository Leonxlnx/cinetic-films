"""Postflight of the held signature, measuring codec residue in each plane."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from delivery import *
from packetcheck import digest
import numpy as np
import zlib

def measure():
    budget()
    n=MASTER.w*MASTER.h
    data=readjson('test/final-screened.json')
    assert digest(MASTER.output)==data['media']['sha256']
    with np.load('test/final-source.npz') as res:
        source=np.unique(res['crc'][STILL:])
        assert len(source)==1
    with np.load('test/final-decode.npz') as res:
        exact=res['crc'][STILL:]
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin','-threads','2',
        '-ss',str(STILL/FPS),'-i',str(MASTER.output),'-map','0:v:0','-an','-pix_fmt','yuv420p',
        '-threads','1','-c:v','rawvideo','-f','rawvideo','pipe:1']
    observed={}
    previous=None
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as p:
        for i,k in enumerate(exact):
            frame=p.stdout.read(n*3//2)
            assert len(frame)==n*3//2
            crc=zlib.crc32(frame)
            assert k==crc
            if crc in observed:
                observed[crc]['count']+=1
                continue
            if i==0: origin=np.frombuffer(frame,dtype='u1').astype('i2')
            delta=np.abs(np.frombuffer(frame,dtype='u1').astype('i2')-origin)
            slices=[delta[:n],delta[n:n+n//4],delta[n+n//4:]]
            planes={}
            for name,d in zip(('Y','Cb','Cr'),slices):
                planes[name]=dict(maximum_code=int(d.max()),samples=int(np.count_nonzero(d)),
                                   mean=float(d.mean()))
            observed[crc]=dict(first=i+STILL,count=1,against_first=planes)
        assert not p.stdout.read(1)
        assert p.wait()==0
    report=dict(file=data['media']['sha256'],first=STILL,count=len(exact),source=1,
        variants=list(observed.values()),centres=data['motion']['centres'])
    exportjson('test/final-hold.json',report)
    print(report)
    budget()

if __name__=='__main__':measure()
