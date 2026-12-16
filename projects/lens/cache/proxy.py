from pathlib import Path
import sys,subprocess
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
from expose import render
from music import *
name=sys.argv[1]
movie=D/'cache'/f'{name}.mp4'
if 'silent' not in sys.argv:
    s=compose()
    y=s.finish()
    assert len(y)==T*2676
    sf.write(D/'out'/f'{name}.wav',y,FS,subtype='PCM_24')
    (D/'prev'/f'{name}-cues.json').write_text(json.dumps(s.cues,indent=2),'utf8')
if 'sound' not in sys.argv:
    render('travel',movie,960,0,2676,2,1,16)
sp.run(['ffmpeg','-v','error','-y','-threads','1','-i',str(movie),
        '-i',str(D/'out'/f'{name}.wav'),'-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',
        '-ar','48000','-threads','2',str(D/'prev'/f'{name}.mp4')],check=True)
print('Ready',D/'prev'/f'{name}.mp4',flush=True)
if 'phone' in sys.argv:sp.run([sys.executable,'-X','utf8',str(D/'cache/mobile.py'),name],check=True)

