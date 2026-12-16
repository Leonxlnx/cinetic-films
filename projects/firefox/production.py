"""Offline production stages. build.py submits them to the shared gate."""
from master import *
from importlib.metadata import version
import platform
import mix,edition
SOURCES=(
 'files/cross.mp4','files/dusky.jpg','files/gulf.jpg','files/siphon.jpg',
 'files/instrumentsans.ttf','files/inter.ttf','files/release-0.svg',
 'files/instrumentsans-OFL.txt','files/inter-OFL.txt',
 'refs/nova.zip','refs/dive04.kml','refs/etopo.csv',
 'music/garage-baker.mp3','sounds/bubbles.mp3','sounds/clicks.mp3',
 'sounds/drops.mp3','sounds/key3.mp3','sounds/key9.mp3','sounds/submerge.mp3')
ART=(
 'files/ocean.jpg','files/desk.jpg','files/dive-track.json','files/enigma.png',
 'files/plate.png','refs/bell-track.json')
SYSTEM_FONTS=('segoeui.ttf','seguisb.ttf')
def check():
    guard.budget(ROOT,10)
    (ROOT/'work').mkdir(exist_ok=True)
    records={Path(x['file']).as_posix():x for x in map(json.loads,(ROOT/'material.jsonl').read_text('utf-8').splitlines())}
    hashes={}
    changed=[]
    for name in SOURCES:
        path=ROOT/name
        if not path.is_file():raise FileNotFoundError(name)
        hashes[name]=sha(path)
        if name in records and hashes[name]!=records[name]['sha256']:changed.append(name)
    for name in SYSTEM_FONTS:hashes[name]=sha(Path('C:/Windows/Fonts')/name)
    tools=['ffmpeg','ffprobe']
    installed={p:version(p) for p in ('numpy','scipy','skia-python','Pillow','uharfbuzz','pyloudnorm','soundfile','beautifulsoup4','requests')}
    installed['Python']=platform.python_version()
    installed['OpenCV']=cv2.__version__
    for cmd in tools:installed[cmd]=sp.check_output([cmd,'-version']).decode('utf-8','replace').splitlines()[0]
    for folder in ('cuts','style','work','refs'):(ROOT/folder).mkdir(exist_ok=True)
    data={'checked':now(),'source_sha256':hashes,'changed_since_download':changed,'versions':installed}
    settle(ROOT/'work'/'inputs.json',data)
    print(f'{len(hashes)} local input hashes including the two installed system fonts. Changes since download: {changed}',flush=True)
    return data
def prepare(rebuild):
    check()
    import specimen,water,footage,enigma,paint
    if rebuild:
        guard.budget(ROOT,10)
        water.render()
        specimen.render()
        enigma.make(offline=True)
        guard.budget(ROOT,10)
        footage.cache()
        footage.record()
    missing=[n for n in ART if not (ROOT/n).is_file()]
    for a,b in ((611,799),(1181,1638)):
        missing.extend(str(p) for i in range(a,b) if not (p:=footage.DIR/f'{i:04d}.jpg').is_file())
    if missing:raise FileNotFoundError(', '.join(missing[:3]))
    art_hashes={n:sha(ROOT/n) for n in ART}
    art_hashes['sampled_fields']={str(i):sha(footage.DIR/f'{i:04d}.jpg') for i in (611,798,1181,1530,1637)}
    settle(ROOT/'work'/'art.json',art_hashes)
    edition.record()
    score=mix.audition('mix-lock',preview=False)
    print('Mix SHA-256',sha(score),flush=True)
    c=ROOT/'cuts'/'mix-C.wav'
    if c.is_file():print('Same as C:',sha(c)==sha(score),flush=True)
def rehearsal():
    from rush import make
    prepare(False)
    make('rough-02','mix-lock',928,'draft')
    # Measure the actual decoded AAC where the music and switch transients meet.
    cmd=['ffmpeg','-nostdin','-hide_banner','-v','info','-threads','1','-i',str(ROOT/'cuts'/'rough-02.mp4'),'-vn','-af','ebur128=peak=true','-f','null','-']
    result=sp.run(cmd,check=True,stderr=sp.PIPE)
    (ROOT/'cuts'/'rough-02-audio.log').write_bytes(result.stderr)
    print(result.stderr.decode('utf-8','replace')[-490:],flush=True)
def finish(crf=15.0,preset='fast',quick=False):
    from screening import inspect
    out=encode('final.mp4',crf,preset)
    poster()
    inspect(out,quick=quick)
    if not quick:
        import optics
        optics.compare(out)
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('stage',choices=['check','prep','cached','proof','finish','ship'])
    args.add_argument('--crf',type=float,default=15.)
    args.add_argument('--preset',default='fast')
    o=args.parse_args()
    if o.stage=='check':check()
    if o.stage in ('prep','cached'):prepare(o.stage=='prep')
    if o.stage=='proof':rehearsal()
    if o.stage=='finish':finish(o.crf,o.preset)
    if o.stage=='ship':
        reels(TICKETS[2])
        finish(o.crf,o.preset,quick=True)

