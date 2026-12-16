"""Independently regenerate all derived audio and artboards from local originals."""
import inputs as env
from receipt import jsonread,save
from pathlib import Path
import argparse,zipfile,hashlib,sys
from shutil import copyfile
from time import perf_counter as clock
from importlib.metadata import version
ARCHIVE='Loyalty Freak Music - MINIMAL AMBIENT BOUNCE - 05 Waiting TTTT.mp3'
TRACK='76fd248cdde46d7a3742a36ffc69a51b9c14a776f0bb5d3831cc18227109029d'

def deny(*a,**k):raise RuntimeError('Offline recovery')
def check(p):
    data=jsonread(p.with_suffix(p.suffix+'.json'))
    if env.digest(p)!=data['sha256']:raise ValueError('Changed outside asset '+p.name)
    return data

def rebuild(o):
    start=clock()
    env.requests.sessions.Session.request=deny
    src=env.ROOT
    music=env.S
    review=env.V
    cache=env.C
    key=o.key
    name=review/(key+'-cues.json')
    base=review/(key+'.json')
    receipt=jsonread(base) if base.exists() else None
    if not all(c.isalnum() or c in '-_' for c in o.take):raise ValueError('take')
    dest=cache/('recovery-'+o.take)
    dest.mkdir(exist_ok=False)
    for folder in ('cache','audio','review'):(dest/folder).mkdir()
    env.C=dest/'cache'
    env.S=dest/'audio'
    env.V=dest/'review'
    evidence={}
    for path in (music/'candidate.zip',env.A/'guide261.png',env.A/'guide262.png',env.A/'guide263.png',cache/'brand.html'):
        evidence[path.relative_to(src).as_posix()]=check(path)
    copyfile(cache/'brand.html',env.C/'brand.html')
    with zipfile.ZipFile(music/'candidate.zip') as archive:
        data=archive.read(ARCHIVE)
        if hashlib.sha256(data).hexdigest()!=TRACK:raise ValueError('Album')
        (env.S/'lfm5.mp3').write_bytes(data)
        rights=archive.read('Licence CC0.txt').decode('utf8')
        if 'creativecommons.org/publicdomain/zero/1.0/'not in rights:raise ValueError('Check artist dedication')
        (env.S/'Licence CC0.txt').write_text(rights,'utf8')
    sources=sorted({cue['source']for cue in jsonread(name)})
    for fx in sources:
        if not fx.endswith('.mp3')or fx=='lfm5.mp3':continue
        path=music/fx
        evidence['audio/'+fx]=check(path)
        copyfile(path,env.S/fx)
    import orchestra,mac,signature,master
    with mac.textures()as cards:
        forms={field:list(cards[field].shape)for field in cards.files}
    symbol=signature.apple()
    wave=orchestra.score(key)
    files=['cache/notes-4.npz']+['audio/'+name for name in sources]
    result={}
    for rel in files:
        h=env.digest(dest/rel)
        target=src/rel
        if receipt is not None:
            expected=receipt['sources'].get(rel,receipt['score'].get(rel))
        else:
            expected=env.digest(target)
        if expected is None:raise ValueError('Missing source receipt '+rel)
        result[rel]=dict(sha256=h,expected=expected,match=h==expected)
    pairs=[(wave,receipt['audio']if receipt else env.digest(cache/wave.name)),
           (env.V/(key+'-cues.json'),receipt['cues']if receipt else env.digest(name))]
    for f,h in pairs:
        actual=env.digest(f)
        result[f.name]=dict(sha256=actual,expected=h,match=actual==h)
    report=review/(key+'-recovery-'+o.take+'.json')
    save(report,dict(originals=evidence,apple_symbol_sha256=hashlib.sha256(symbol.tobytes()).hexdigest(),artboards=forms,
                     comparisons=result,elapsed=clock()-start,python=sys.version,versions={k:version(k) for k in ('numpy','Pillow','scipy','skia-python','uharfbuzz','fonttools','moderngl','soundfile','psutil')}))
    mismatches=[rel for rel,x in result.items() if not x['match']]
    if mismatches:raise ValueError(mismatches)
    if o.restore:
        for rel in files:
            if not (src/rel).exists():
                with (src/rel).open('xb') as f:f.write((dest/rel).read_bytes())
    print(report,len(result),'hashes matched.',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='master-a')
    p.add_argument('--take',default='one')
    p.add_argument('--restore',action='store_true')
    rebuild(p.parse_args())

