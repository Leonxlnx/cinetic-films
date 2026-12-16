"""Queue the native edit in two independent batches. Source and score have separate receipts."""
from inputs import *
from receipt import receipts,stage,join
import movie,proof,score
import argparse
CUES=(0,447,968,1285,1500,1980,2157,2640)
KEYS='city notes seconds beams eclipse reverse brand'.split()
picture_modules='after aperture core dallas design desktop ephemeris inputs mechanism movie pages prism projector proof show signature state sun transit window'.split()
caches='after-3-0.npz board-4-0.npz clouds.png dallas.json dallas.npy inscriptions-4.npz letters-v1.npz letters-v4.npz phases.npy phases.json prism-3.npy skyline-1.png streamers.npy u1-gui.npz'.split()
def picture():
    source=[ROOT/(x+'.py')for x in picture_modules]+[ROOT.parent/'ink.py']+list(ROOT.glob('*.glsl'))
    source+=[C/f for f in caches]
    source+=[p for p in A.rglob('*')if p.is_file()and p.with_suffix(p.suffix+'.json').is_file() and p.name not in ['mark.png','day130.jpg','rooftop_day.hdr']]
    return receipts(source)
def main(opt):
    dest=C/('native-'+opt.key)
    dest.mkdir(exist_ok=True)
    files=picture()
    paths=[dest/f'{i}-{k}.mp4' for i,k in enumerate(KEYS)]
    stage_view=None
    for i in opt.shots:
        if stage_view is None:
            stage_view=movie.Show(1920,4)
        stage(stage_view,files,movie.shutter,proof.command,paths[i],CUES[i],CUES[i+1])
    if picture()!=files:raise AssertionError('Changed during render')
    if opt.join:
        key='master-'+opt.key
        wave=score.score(key)
        cues=V/(key+'-cues.json')
        from mix import source
        sf=[ROOT/name for name in ['score.py','mix.py','state.py']]
        sf.extend(source(x['source'])for x in json.loads(cues.read_text('utf8')))
        join(paths,files,wave,cues,receipts(sf),V/(key+'.mp4'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--shots',type=int,nargs='*',default=[])
    p.add_argument('--key',default='a')
    p.add_argument('--join',action='store_true')
    main(p.parse_args())

