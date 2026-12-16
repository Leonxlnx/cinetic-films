"""Private study of four supplied references. Never part of the production."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
PROJECTS=ROOT.parent
sys.path.insert(0,str(PROJECTS))
import guard
guard.gentle()
import json,subprocess
STUDY=PROJECTS.parent/'work'/'nine'
sys.path.insert(0,str(STUDY))
import detail

# Each study has a short sync window at native cadence, a broader
# reading sample and a compact audio excerpt on the original timeline.
CASES={
    2:([(229,243,1),(247,263,1)],[(206,270,4),(288,332,4)],8.12,5.25),
    5:([(515,533,1),(549,561,1)],[(486,586,4),(592,620,4)],7.92,2.38),
    7:([(60,90,1)],[(0,99,5),(132,159,3)],.0,2.98),
    8:([(391,411,1),(415,425,1)],[(292,369,5),(381,444,4)],9.72,5.12)
}

def main():
    refs={row['number']:row for row in json.loads((STUDY/'sources.json').read_text(encoding='utf8'))}
    for key,(fast,slow,a,b) in CASES.items():
        guard.budget(ROOT,10)
        name=str(key)
        info=refs[key]
        for tag,ranges,count in [('native',fast,6),('clock',slow,6)]:
            detail.inspect(name,ranges)
            detail.sheet(name,ranges,width=197,cols=count,target=ROOT/'ref'/f'read-{name}-{tag}.jpg')
        args=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','1','-filter_threads','1',
              '-ss',str(a),'-i',info['path'],'-vn','-t',str(b),'-ac','2','-ar','24000','-c:a','pcm_s16le',
              '-y',str(ROOT/'ref'/f'read-{name}.wav')]
        subprocess.run(args,check=True)
    print(guard.report(ROOT))
if __name__=='__main__':main()
