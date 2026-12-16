from common import *
import json,re
import numpy as np
from scipy import signal
import soundfile as sf
def take(names,out='ideas',parts=((12,5),(48,6))):
    clip=[]
    for name in names:
        k=name[:3]
        n=int(name[3:])
        info=json.loads((R/(k+'.json')).read_text())[n]
        print(info['title'],info['source'],flush=True)
        try:
            src=page(info['source'],name)
            licenses=[q.get('href') for q in src.find_all('a') if 'creativecommons.org/' in q.get('href','')]
            print(' '.join(licenses))
            if not any('/by/' in u or '/zero/' in u for u in licenses): continue
            path=M/f'{name}-CC.mp3'
            if not path.exists():
                import requests
                with requests.get(info['playbackUrl'],stream=True,timeout=22) as response:
                    u=response.url
                    if not (u.startswith('https://files.freemusicarchive.org/') and u.endswith('.mp3')): continue
                fetch(u,path)
            with sf.SoundFile(path) as f:
                hz=f.samplerate
                print(f.frames/hz,'sec')
                if f.frames/hz<20:continue
                for off,sec in parts:
                    f.seek(min(int(off*hz),f.frames-int(sec*hz)))
                    x=f.read(frames=int(sec*hz),always_2d=True,dtype='float32')
                    x=signal.resample_poly(x.mean(1),16000,hz)
                    x=x*(.132/(np.sqrt(np.mean(x*x))+1e-8))
                    x[:128]*=np.linspace(0,1,128);x[-128:]*=np.linspace(1,0,128)
                    clip.append(x)
            clip.append(np.zeros(7500))
            guard.budget(D,10)
        except Exception as e: print(e)
    if clip:sf.write(P/f'{out}.wav',np.concatenate(clip),16000)
if __name__=='__main__':take(sys.argv[1:])
