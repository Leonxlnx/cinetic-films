from pathlib import Path
import sys,subprocess
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
from score import *
from expose import render
def mix(name,duration):
    s=Score(duration)
    m=[(0,-12.1),(.4,-11.3),(.52,-15.1),(.93,-11.),(1.23,-7.3),(1.54,-4.68),
       (2.12,-4.34),(2.43,-6.14),(2.71,-4.56),(3.3,-4.44),(3.51,-5.27)]
    if duration>4.:
        m+=[(3.64,-7.2),(3.86,-5.1),(4.43,-4.7),(5.07,-5.1),(5.5,-4.),(6.34,-3.93),
            (6.81,-7.1),(7.02,-4.9),(7.52,-5.08),(7.69,-6.4),(7.925,-4.34),(8.64,-4.75)]
        s.lamps()
    s.music_at(100.486,0.,duration,m)
    s.night()
    y=s.finish()
    sf.write(D/'out'/f'{name}.wav',y,FS,subtype='PCM_24')
    (D/'prev'/f'{name}-cues.json').write_text(json.dumps(s.cues,indent=2),'utf8')
    sp.run(['ffmpeg','-v','error','-y','-threads','1','-i',str(D/'cache'/f'{name}.mp4'),
            '-i',str(D/'out'/f'{name}.wav'),'-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',
            '-ar','48000','-threads','2',str(D/'prev'/f'{name}.mp4')],check=True)
    sp.run([sys.executable,'-X','utf8',str(D/'cache/mobile.py'),name],check=True)
if __name__=='__main__':
    if 'street' in sys.argv:
        name='street-A'
        duration=8.85
        if 'sound' not in sys.argv:
            render('asakusa',D/'cache'/f'{name}.mp4',800,0,round(duration*60),2,1,15)
        mix(name,duration)
        sys.exit(0)
    for opt in [1,0]:
        name='drop-'+['clear','invert'][opt]
        duration=3.5
        render('drop',D/'cache'/f'{name}.mp4',704,0,round(duration*60),2,opt,15)
        mix(name,duration)

