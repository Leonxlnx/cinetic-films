"""Rebuild film-specific plates and the score from the retained inputs without a network."""
import inputs as env
import argparse,sys,os
from pathlib import Path
from time import perf_counter as clock
from shutil import copyfile
import json
from types import SimpleNamespace
from importlib.metadata import version

def deny(*args,**kwargs):raise RuntimeError('Recovery requires retained local sources')
def setup(path):
    path.mkdir(exist_ok=True,parents=True)
    env.C=path
    env.V=path
    env.requests.sessions.Session.request=deny

def rebuild():
    import core,design,mechanism,desktop,prism,pages,after,transit,sun
    # Stage.sky_load also creates GL textures. For this check we retain
    # the exact plate construction but skip allocation on the graphics card.
    view=SimpleNamespace(textures={},texture=lambda *args:SimpleNamespace())
    core.Stage.sky_load(view)
    mechanism.skyline()
    for task in (mechanism.assets,after.art,pages.cards,desktop.atlas,design.resources,lambda:design.resources('v4',438,False)):
        env.budget(env.ROOT)
        with task() as bundle:print(bundle.files,flush=True)
    prism.distance()
    transit.extract()
    sun.stack()
    sun.field()

def main(o):
    start=clock()
    cache,review=env.C,env.V
    title='master-'+o.key
    receipt=json.loads((review/(title+'.json')).read_text('utf8'))
    path=cache/('recovery-'+o.take)
    if path.exists() and not o.resume:raise FileExistsError('Use a new recovery take or --resume')
    setup(path)
    sources={**receipt['sources'],**receipt['score']}
    for name,value in sources.items():
        check=env.ROOT/name
        if check.parent==cache:continue
        if not check.is_file()or env.digest(check)!=value:raise ValueError('Input mismatch '+name)
    rebuild()
    import score,master
    wave=score.score(title)
    def row(f,expected):
        actual=env.digest(f)
        return dict(file=f.name,match=actual==expected,bytes=f.stat().st_size,sha256=actual,expected=expected)
    plates=[row(path/name,sources['cache/'+name])for name in master.caches]
    sound=[row(wave,receipt['audio']),row(path/(title+'-cues.json'),receipt['cues'])]
    fonts=[row(f,env.digest(cache/f.name))for f in sorted(path.glob('dm-*.ttf'))if (cache/f.name).is_file()]
    details=dict(seconds=clock()-start,source_entries=len(sources),plates=plates,score=sound,fonts=fonts,
                 python=sys.version,versions={k:version(k) for k in ('numpy','Pillow','scipy','skia-python','uharfbuzz','fonttools','moderngl','soundfile','psutil')})
    out=review/(title+'-recovery-'+o.take+'.json')
    out.write_text(json.dumps(details,indent=2,ensure_ascii=False),'utf8')
    pending=[item['file']for item in plates+sound+fonts if not item['match']]
    if pending:raise ValueError('Check reconstructed inputs '+repr(pending))
    if o.restore:
        for item in plates+fonts:
            f=path/item['file']
            target=cache/f.name
            if target.exists():
                if env.digest(target)!=item['sha256']:raise ValueError('Preserving differing plate '+target.name)
                continue
            with target.open('xb') as dst, f.open('rb') as src:
                from shutil import copyfileobj
                copyfileobj(src,dst,length=1024**2)
    print(out,len(plates),'plates',len(fonts),'fonts and both score files match.',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='a')
    p.add_argument('--take',default='one')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--restore',action='store_true',help='Replace missing plates only after matching the receipt.')
    main(p.parse_args())

