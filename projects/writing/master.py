"""Resume individual Writing Tools shots, then join original samples and AAC."""
from inputs import *
from receipt import receipts,stage,join
import movie,encode,orchestra
import argparse

CUES=(0,319,633,900,1035,1575,1830,2031,2115,2610)
KEYS='ellipsis selection menu icon pressure punctuation notes return lockup'.split()
MODULES='encode exposure graph inputs mac master movie notes opening paragraph pick points press receipt returning ribbons signature studio text turn'.split()
FONT_NAMES='Display Text Semibold Strong'.split()
UI_FILES=('guide262.png','guide263.png')

def picture():
    if not (C/'notes-4.npz').exists():
        import mac
        with mac.textures() as cache:assert len(cache.files)==7
    source=[ROOT/(x+'.py')for x in MODULES]+[ROOT.parent/'ink.py']
    source+=list(ROOT.glob('*.glsl'))+list(ROOT.glob('*.vert'))
    source+=[ROOT.parent/'assets'/(k+'.ttf')for k in FONT_NAMES]
    source+=[A/f for f in UI_FILES]+[C/'brand.html',C/'notes-4.npz']
    return receipts(source)

def scorefiles(cues):
    from sound import source
    files=[ROOT/f for f in ('inputs.py','sound.py','orchestra.py','score.py','voice.py')]
    files.extend(source(x['source'])for x in json.loads(cues.read_text('utf8')))
    return receipts(files)

def main(opt):
    dest=C/('native-'+opt.key)
    dest.mkdir(exist_ok=True)
    files=picture()
    paths=[dest/f'{i}-{k}.mp4' for i,k in enumerate(KEYS)]
    print('Shots',opt.shots,flush=True)
    render=None
    for i in opt.shots:
        if render is None:render=movie.Film(1920,2)
        stage(render,files,movie.shutter,encode.command,paths[i],CUES[i],CUES[i+1],crf=opt.crf)
    if picture()!=files:raise AssertionError('Changed during render')
    if opt.join:
        key='master-'+opt.key
        wave=orchestra.score(key)
        cues=V/(key+'-cues.json')
        join(paths,files,wave,cues,scorefiles(cues),V/(key+'.mp4'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--shots',type=int,nargs='*',default=[],choices=list(range(len(KEYS))))
    p.add_argument('--key',default='a')
    p.add_argument('--crf',type=float,default=14.85)
    p.add_argument('--join',action='store_true')
    main(p.parse_args())

