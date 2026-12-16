"""Index the files actually used by the production without contacting any service."""
import argparse,hashlib,zipfile
from urllib.parse import quote
import reels as r
D=r.D
PHOTO={
    'city0':('Maarten Heerlien','CC BY 2.0'),
    'city2':('Maarten Heerlien','CC BY 2.0'),
    'restaurant2':('nesnad','CC BY 3.0'),
    'lift5':('Guilhem Vellut','CC BY 2.0'),
    'noodles1':('City Foodsters','CC BY 2.0'),
    'noodles8':('City Foodsters','CC BY 2.0')}
def manifest():
    folder=D/'cache'
    pictures=r.read(folder/'options.json')
    recordings=r.read(folder/'audio-links.json')
    symbols=r.read(D/'type/icons/sources.json')
    fonts=r.read(folder/'type-links.json')
    clips=r.validate_mix()
    used=set(x for x in clips['inputs'] if x.startswith('audio/'))
    for entry in (r.COMMON,*r.PARTS):
        used.update(x for x in entry.split() if x.startswith(('source/','type/')))
    used.update(f.relative_to(D).as_posix() for f in (D/'type/icons').glob('*.svg'))
    packs={}
    for archive in sorted(folder.glob('*.zip')):
        with zipfile.ZipFile(archive) as z:
            fields={}
            for path in z.namelist():
                key='audio/'+path.split('/')[-1]
                if key in used:
                    if key in packs:raise RuntimeError('Duplicate recording '+key)
                    fields[key]=hashlib.sha256(z.read(path)).hexdigest()
            if not fields:continue
            rule=D/'audio'/(archive.stem+'-LICENSE.txt')
            raw=z.read('License.txt')
            if not rule.exists():rule.write_bytes(raw)
            if rule.read_bytes()!=raw:raise RuntimeError('Sound license mismatch.')
            for asset,h in fields.items():
                packs[asset]=(archive.stem,rule.relative_to(D).as_posix(),h,r.digest(archive))
    result={}
    for file in sorted(used):
        p=D/file
        license_file=None
        h=r.digest(p)
        if p.suffix=='.jpg':
            author,credit=PHOTO[p.stem]
            origin='https://commons.wikimedia.org/wiki/'+quote(pictures[p.stem].replace(' ','_'),safe=':_,()@')
        elif p.name=='play-icon.png':
            author='Google';credit='Google Lens product identification, independent study'
            origin='https://play.google.com/store/apps/details?id=com.google.ar.lens&hl=en'
        elif p.suffix=='.ttf':
            author='Google Fonts';credit='SIL Open Font License 1.1'
            origin=fonts[file];license_file='type/'+p.stem+'-OFL.txt'
        elif p.suffix=='.svg':
            author='Google Material Icons';credit='Apache 2.0'
            origin=symbols[p.name];license_file='type/icons/LICENSE'
        elif p.name=='neon.mp3':
            author='Scott Buckley';credit='Neon, CC BY 4.0'
            origin='https://www.scottbuckley.com.au/library/neon/'
        elif p.name=='rain.ogg':
            author='ジダネ';credit='Public domain'
            origin='https://commons.wikimedia.org/wiki/File:Rain.ogg'
        elif p.stem in recordings:
            author=recordings[p.stem]['author'];credit='Public domain'
            origin=recordings[p.stem]['page']
        elif file in packs:
            tag,license_file,recorded,pack=packs[file]
            if recorded!=h:raise RuntimeError('The recording differs from its source archive '+file)
            author='Kenney';credit='CC0 1.0';origin='https://kenney.nl/assets/'+tag
        else:raise ValueError('Missing source description for '+file)
        entry=dict(title=p.name,author=author,credit=credit,origin=origin,sha256=h,bytes=p.stat().st_size)
        if license_file:
            entry['license_file']=license_file
            entry['license_sha256']=r.digest(D/license_file)
        if file in packs:entry['pack_sha256']=pack
        result[file]=entry
    return dict(production=result)
def verify(file):
    failed=[]
    m=r.read(file)
    for name,item in m['production'].items():
        if not (D/name).is_file() or r.digest(D/name)!=item['sha256']:failed.append(name)
        if 'license_file' in item:
            lic=D/item['license_file']
            if not lic.is_file() or r.digest(lic)!=item['license_sha256']:failed.append(item['license_file'])
    if failed:raise SystemExit('Missing or changed '+str(sorted(set(failed))))
    print(len(m['production']),'original files and matching license records checked.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true',help='Re-index the original production sources.')
    args=p.parse_args()
    file=D/'sources.json'
    if args.write:r.dump(file,manifest())
    verify(file)
