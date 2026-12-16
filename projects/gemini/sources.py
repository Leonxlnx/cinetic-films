"""Build or verify the source receipt. No network or account is required."""
from pathlib import Path
import argparse,sys
import reels as r
D=r.D
Google='https://gemini.google/about/'
def manifest():
    local=D/'cache'
    direct=r.read(local/'downloads.json')
    packs=r.read(local/'kenney.json')
    score=r.validate_mix()
    cards={}
    refs=set()
    for i in range(len(r.NAMES)):
        refs.update(r.stream(i,1920,17.25)['inputs'])
    production=set(t for t in refs if t.startswith(('type/','source/')))
    production.update(x for x in score['inputs'] if x.startswith('audio/'))
    for src in sorted(production):
        raw=D/src;name=raw.name
        license_file=None
        if src.endswith('.ttf'):
            rule='SIL Open Font License 1.1'
            origin=direct[src]
            license_file=f'type/{raw.stem}-OFL.txt'
        elif src.startswith('type/icons/'):
            rule='Google Material Icons, Apache 2.0'
            origin=direct[src]
            license_file='type/icons/LICENSE'
        elif src.startswith('source/'):
            rule='Google brand material. Product identification in this independent study.'
            origin=Google if name=='lockup.svg' else direct[src]
        elif src.endswith('.mp3'):
            rule='Scott Buckley, Origami, CC BY 4.0'
            origin='https://www.scottbuckley.com.au/library/origami/'
        elif src.endswith('.ogg'):
            matches=[p for p,values in packs.items() if name in values['selected']]
            if len(matches)!=1:raise RuntimeError('Check pack assignment for '+src)
            tag=matches[0]
            rule='Kenney, CC0 1.0'
            origin=packs[tag]['source']
            license_file=next((D/'audio').glob(tag+'-LICENSE*')).relative_to(D).as_posix()
        else:raise ValueError(src)
        item=dict(origin=origin,credit=rule,sha256=r.digest(raw),bytes=raw.stat().st_size)
        if license_file:
            item['license_file']=license_file
            item['license_sha256']=r.digest(D/license_file)
        if src.endswith('.ogg'):
            item['pack_sha256']=packs[tag]['sha256']
        if name=='lockup.svg':
            item['locator']='Inline 288 × 65 SVG from the product website header'
        cards[src]=item
    return dict(data=dict(name='lineup.csv',sha256=r.digest(D/'lineup.csv'),credit='Original fictional lineup'),
                production=cards)
def verify(src):
    failures=[]
    m=r.read(src)
    if r.digest(D/'lineup.csv')!=m['data']['sha256']:failures.append('lineup.csv')
    for name,item in m['production'].items():
        if not (D/name).is_file() or r.digest(D/name)!=item['sha256']:failures.append(name)
        if 'license_file' in item:
            lic=D/item['license_file']
            if not lic.is_file() or r.digest(lic)!=item['license_sha256']:failures.append(item['license_file'])
    if failures:raise SystemExit('Missing or changed source files '+str(sorted(set(failures))))
    print(len(m['production']),'production assets and their local license records checked.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true',help='Regenerate after a new score or source edit.')
    args=p.parse_args()
    file=D/'sources.json'
    if args.write:r.dump(file,manifest())
    verify(file)
