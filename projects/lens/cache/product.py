from pathlib import Path
import sys,subprocess
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
from expose import render
from score import *
name=sys.argv[1]
movie=D/'cache'/f'{name}.mp4'
duration=20.85
start=8.5
if 'sound' not in sys.argv:
    render('travel',movie,704,round(start*60),round(duration*60),2,1,15)
from middle import story
s=Score(duration)
story(s)
s.lamps();s.sign(t=20.,var=2)
y=s.finish()[samples(start):]
fade(y,.034,.001)
sf.write(D/'out'/f'{name}.wav',y,FS,subtype='PCM_24')
(D/'prev'/f'{name}-cues.json').write_text(json.dumps(s.cues,indent=2),'utf8')
sp.run(['ffmpeg','-v','error','-y','-threads','1','-i',str(movie),
        '-i',str(D/'out'/f'{name}.wav'),'-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',
        '-ar','48000','-threads','2',str(D/'prev'/f'{name}.mp4')],check=True)
sp.run([sys.executable,'-X','utf8',str(D/'cache/mobile.py'),name],check=True)

