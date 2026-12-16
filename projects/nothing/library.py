"""Catalogue individual freely licensed recordings, retaining original item links."""
from common import *
import json,re
import soundfile as sf
from scipy import signal
import numpy as np

catalog=[
('Kodack',271010),('21100495',655322),('philberts',71417),
('Headphaze',696763),('Headphaze',696761),('Headphaze',696755),('Headphaze',696760),
('Nox_Sound',553077),('jacko4526',656030),('PotatokingXII',352875),('twisterad3',413838),
('lolamadeus',217181),('Geoff-Bremner-Audio',684077),('Koops',20252),('yfjesse',579880),
('EvanBoyerman',753844),('khenshom',516486),('StevenMyat_',676387)]
def find(name,number):
    url=f'https://freesound.org/people/{name}/sounds/{number}/'
    soup=page(url,'cc'+str(number))
    licenses=[t.get('href') for t in soup.find_all('a') if 'creativecommons.' in str(t.get('href'))]
    print(number,name,licenses[:1],flush=True)
    license=next((k for k in licenses if '/publicdomain/zero/' in k),None)
    if not license:return
    player=soup.select_one('.bw-player')
    src=player.get('data-ogg')
    if not src or not src.startswith('https://cdn.freesound.org/previews/'):return
    if float(player.get('data-duration','0.'))>(145. if number==696755 else 45.):return
    dest=M/f'{number}.ogg'
    try:
        fetch(src,dest)
        with sf.SoundFile(dest) as f:
            print(f'{f.frames/f.samplerate:.3f}s · {f.samplerate}Hz | {f.channels}ch | {player.get("data-title")}',flush=True)
        return {'creator':name,'number':number,'title':player.get('data-title'),'license':license.replace('http:','https:'),'source':url,'audio':src,'file':dest.name}
    except Exception as e:print(e)
def load():
    p=R/'recordings.json'
    return json.loads(p.read_text(encoding='utf8')) if p.exists() else {}
def get():
    items=load()
    for name,num in catalog:
        if str(num) in items:continue
        try:
            item=find(name,num)
            if item:
                items[str(num)]=item
                (R/'recordings.json').write_text(json.dumps(items,indent=2,ensure_ascii=False),encoding='utf8')
        except Exception as e:print(e)
def listen(numbers,start=0,dur=4.5):
    out=[]
    for number in numbers:
        path=M/f'{number}.ogg'
        if not path.exists():continue
        with sf.SoundFile(path) as f:
            f.seek(round(f.samplerate*start));x=f.read(round(f.samplerate*dur),always_2d=True,dtype='float32')
            x=signal.resample_poly(x.mean(1),16000,f.samplerate)
        x*=.77/(np.max(abs(x))+1e-8)
        out.append(x);out.append(np.zeros(4192))
        print(number,round(sum(len(a) for a in out)/16000,3),flush=True)
    if out:sf.write(P/'library.wav',np.concatenate(out),16000)
def timing():
    items=load()
    for key in items:
        with sf.SoundFile(M/items[key]['file']) as f:
            x=f.read(int(f.samplerate*18.),always_2d=True,dtype='float32').mean(1)
            rate=f.samplerate
        x=signal.sosfilt(signal.butter(2,170.,'highpass',fs=rate,output='sos'),x)
        p=round(rate*.002)
        q=(len(x)//p)*p
        env=np.max(np.abs(x[:q].reshape(-1,p)),axis=1)
        peaks=signal.find_peaks(env,prominence=.045*env.max(),distance=40)[0]
        top=sorted(sorted(peaks,key=lambda a:-env[a])[:14])
        marks=[]
        for i in top:
            u=max(0,i-24)
            threshold=env[i]*.080
            quiet=np.flatnonzero(env[u:i]<threshold)
            cue=(u+int(quiet[-1])+1)*p/rate if quiet.size>0 else i*p/rate
            marks.append(dict(onset=round(cue,4),peak=round(i*p/rate,4),rel=round(float(env[i]/env.max()),3)))
        print(key,' '.join(f"{e['onset']:.3f}:{round(e['rel']*100)}" for e in marks))
        items[key]['attacks']=marks
    (P/'source-attacks.json').write_text(json.dumps(items,indent=2,ensure_ascii=False),encoding='utf8')
if __name__=='__main__':
    get()
    if 'timing' in sys.argv:timing()
