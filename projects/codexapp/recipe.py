"""Rebuild local work plates one department at a time. No external requests."""
from base import *
from importlib.metadata import version
import argparse
from datetime import datetime,timezone
SOUND_NAMES=['chime','keys','mouse','palm','paper','silk']
FACES=['Text','Semibold','Display']
def ledger():
    checked=[]
    names=['app-drag.svg','app-mic.svg','app-settings-slider.svg','arrow-up.svg',
           'navigation-home-filled.svg','navigation-library.svg','mono.ttf','designed.webp',
           'launch-opengraph.png','product-opengraph.png','mono-ofl.txt','inter-ofl.txt']
    inputs=[RAW/n for n in names]
    inputs.extend([AUDIO/'i2.mp3',*(AUDIO/f'source-{k}.wav'for k in SOUND_NAMES)])
    for p in inputs:
        receipt=load(Path(str(p)+'.json'))
        actual=sign(p)
        if receipt.get('sha256')!=actual:
            raise ValueError(f'The local source no longer matches the receipt for {here(p)}.')
        checked.append({'path':here(p),'sha256':actual,'source':receipt['source']})
    state={'checked':checked,'fonts':{},'parameters':{},'runtime':{},
           'utc':datetime.now(timezone.utc).isoformat(timespec='seconds')}
    for k in FACES:
        p=H.parent/'assets'/(k+'.ttf')
        state['fonts'][here(p)]=sign(p)
    for p in [SEE/'guide1-icons.json',SEE/'guide2-icons.json',SEE/'origins.json',
              *(AUDIO/(n+'.json')for n in SOUND_NAMES)]:
        state['parameters'][here(p)]=sign(p)
    for package in ('moderngl','glcontext','numpy','scipy','Pillow','skia-python',
                    'uharfbuzz','psutil','soundfile','pyloudnorm'):
        state['runtime'][package]=version(package)
    state['runtime']['python']=sys.version
    save(SEE/'offline-state.json',state)
    print(len(inputs),'original source hashes verified',flush=True)
def browser():
    from example_test import files,verify,shadercheck
    from webproof import replay
    from fallback_test import verify as static_paths
    files()
    verify()
    shadercheck()
    replay()
    static_paths()
    revisions=load(H/'example'/'changes.json')
    assert [r['values']for r in revisions]==[[10,0,6,0],[8,0,5,0]]
    print('The example has two revisions. Added lines by file:',[r['values'][::2]for r in revisions],flush=True)
def artwork():
    import tiles
    tiles.build()
    for name in ('app.png','type.json','type.png'):
        print('plate',name,sign(CACHE/name),flush=True)
def music():
    from score import make
    from mixdesk import produce
    make('a')
    room()
    produce('c',publish=True,rebuild=True)
    from media import validate_stems
    info=validate_stems()
    print('stem checksums',info['stems'],flush=True)
def main():
    q=argparse.ArgumentParser()
    q.add_argument('stage',choices=['check','site','art','mix'])
    a=q.parse_args()
    for p in (CACHE,SEE,V):
        p.mkdir(exist_ok=True)
    ledger()
    if a.stage=='art':artwork()
    if a.stage=='site':browser()
    if a.stage=='mix':music()
if __name__=='__main__':main()
