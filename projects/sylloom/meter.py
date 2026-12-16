"""Source beat analysis. Source-time attacks and edits are distinct from animation time."""
from pathlib import Path
import sys
import subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
import json, hashlib, re
import numpy as np
from scipy import signal
import soundfile as sf
from functools import lru_cache

R=48000
A=P/'assets'; C=P/'cache'
BEAT=23040
BAR=4*BEAT
SOURCES={'clap':('Sorinious_Genious','561089','Clap 1.wav'),'cloth':('nincamindza07','843001','sheets sound')}
SOURCES['kick']=('Renovatio871','192556','Kick_Soft & bright_#3.wav')
def write_json(path,v):
    path.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n','utf-8')
def download_fx():
    import requests
    L={}
    for title,(owner,n,description) in SOURCES.items():
        dest=A/f'{title}.mp3'
        page=f'https://freesound.org/people/{owner}/sounds/{n}/'
        t=requests.get(page,timeout=12); t.raise_for_status()
        assert 'creativecommons.org/publicdomain/zero/' in t.text
        files=list(dict.fromkeys(re.findall(r'https://cdn\.freesound\.org/previews/[0-9]+/'+n+r'_[a-z0-9_\-]+-hq\.mp3',t.text)))
        print(title,files,flush=True)
        if not files: raise RuntimeError([s[:130] for s in t.text.splitlines() if '.mp3' in s][:5])
        if not dest.exists():
            r=requests.get(files[0],timeout=18)
            r.raise_for_status()
            assert len(r.content)>2500 and b'<html' not in r.content[:126]
            dest.write_bytes(r.content)
        L[title]=dict(author=owner,title=description,record=page,version=files[0],license='https://creativecommons.org/publicdomain/zero/1.0/',sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    L['designed']=dict(author='KV',title='Designed',record='https://www.youtube.com/watch?v=cHMAFXzvgxA',download='https://www.free-stock-music.com/kv-designed.html',license='https://creativecommons.org/licenses/by/4.0/',sha256=hashlib.sha256((A/'designed.mp3').read_bytes()).hexdigest())
    L['Onest']=dict(author='The Onest Project Authors',record='https://github.com/google/fonts/tree/main/ofl/onest',download='https://raw.githubusercontent.com/google/fonts/main/ofl/onest/Onest%5Bwght%5D.ttf',license='SIL Open Font License 1.1, assets/OFL.txt',sha256=hashlib.sha256((A/'Onest.ttf').read_bytes()).hexdigest())
    write_json(A/'sources.json',L)

@lru_cache(maxsize=4)
def source(title):
    a=A/f'{title}.mp3'
    sourcehash=hashlib.sha256(a.read_bytes()).hexdigest()
    dest=C/(sourcehash[:16]+'.npy')
    if not dest.exists():
        r=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(a),'-ac','2','-ar',str(R),'-f','f32le','-'])
        np.save(dest,np.frombuffer(r,dtype='<f4').reshape(-1,2))
    return np.load(dest,mmap_mode='r')

def db(x):
    return 20*np.log10(1e-8+np.asarray(x))
def rms(y,axis=None):
    return np.sqrt(np.mean(np.square(y),axis=axis))
def energy(x,step):
    return rms(x[:(len(x)//step)*step].reshape(-1,step),1)
def band(x,edges):
    return signal.sosfilt(signal.butter(3,edges,'bandpass',fs=R,output='sos'),x).astype(np.float32)
def rise(x):
    y=20*np.log10(1e-4+x)
    return y[3:]-y[:-3]
def probe_fx():
    z=[]
    for title in SOURCES:
        y=source(title).mean(1)
        level=db(energy(y,48))
        threshold=max(-58,float(level.max())-24)
        on=int(np.argmax(level>threshold))
        print(title,len(y)/R,'peak dB',db(abs(y).max()),'starts',on,'ms','strongest',int(np.argmax(level)))
        print(' '.join(str(round(i))for i in db(energy(y,1200 if len(y)<2*R else 4800))))
        z.extend([np.zeros(6000),y*.6/abs(y).max()])
    sf.write(P/'study'/'material.wav',np.hstack(z)[::2],R//2)

def score_chart(shift):
    y=source('designed').mean(axis=1)
    print('length',len(y),len(y)/R)
    features={}
    for title,edges in dict(bass=(36,95),mid=(115,2700),top=(4400,15500)).items():
        z=band(y,edges)
        e=energy(z,48)
        feat=rise(e)
        br=np.argmax(feat[:len(feat)//480*480].reshape(-1,480).mean(0))
        ar=np.argsort(np.mean(e[:len(e)//480*480].reshape(-1,480),0))[-5:]
        print(title,'strongest rise at',br,'max',ar,'ms')
        features[title]=e
    for level in [-60,-45,-30,-24,-20]:
        print('first peak',level,np.argmax(db(np.abs(y[:2*R]))>level)/R)
    print('bar       start    low-mid-high [RMS]       K on each beat     H at 2,4      H at offbeats by beats 1,2,3,4')
    grid=[]
    for i in range(81):
        # Each summary covers only the first 80 ms to leave room for the sharper note.
        s=round(shift+i*1920)
        if s+1770>=len(y)/48:break
        row=[s]+[round(db(rms(v[s:s+1920]))) for v in features.values()]
        for tag,offsets in [('bass',[0,480,960,1440]),('top',[480,1440]),('top',[240,720,1200,1680])]:
            for o in offsets:
                row.append(round(db(rms(features[tag][s+o:s+o+80]))))
        grid.append(row)
        print(f'{i:2d} {s/1000:10.3f}',*(f'{x:4d}'for x in row[1:4]),' ',*(f'{x:3d}'for x in row[4:8]),'  ',*(f'{x:3d}'for x in row[8:10]),'  ',*(f'{x:3d}'for x in row[10:]))
    write_json(P/'study'/'grid.json',grid)

if __name__=='__main__':
    guard.budget(P,10)
    if 'score' in sys.argv: score_chart(50)
    if 'fx' in sys.argv: download_fx();probe_fx()
