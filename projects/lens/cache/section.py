"""Paired image and sound print through a selected section."""
from pathlib import Path
import sys,subprocess
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
from expose import render
from music import *
name=sys.argv[1]
start,last,width,exposures=map(int,sys.argv[2:6])
movie=D/'cache'/f'{name}.mp4'
if 'sound' not in sys.argv:
    render('travel',movie,width,start,last,exposures,1,16,'fine' in sys.argv)
if 'existing' in sys.argv:
    y=sf.read(D/'out/tokyo-01.wav',dtype='float32')[0][start*T:last*T]
else:
    s=compose()
    y=s.finish()[start*T:last*T]
    (D/'prev'/f'{name}-cues.json').write_text(json.dumps(s.cues,indent=2),'utf8')
fade(y,.034,.263)
sf.write(D/'out'/f'{name}.wav',y,FS,subtype='PCM_24')
sp.run(['ffmpeg','-v','error','-y','-threads','1','-i',str(movie),
        '-i',str(D/'out'/f'{name}.wav'),'-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',
        '-ar','48000','-threads','2',str(D/'prev'/f'{name}.mp4')],check=True)
if 'phone' in sys.argv:sp.run([sys.executable,'-X','utf8',str(D/'cache/mobile.py'),name],check=True)
