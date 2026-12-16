"""Verify local inputs. Only the artwork and type references can be restored online."""
from pathlib import Path
import argparse, hashlib, json, urllib.parse, urllib.request, sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import guard
guard.gentle()

def proof(payload, source):
    if hashlib.sha256(payload).hexdigest() != source['sha256']:
        raise ValueError(f'Content differs from receipt {source["sha256"]}.')

def retrieve(name, source):
    destination = (HERE / name).resolve()
    if not name.startswith(('source/','type/')):
        raise ValueError(f'Only artwork and type references can be restored. Check {name}.')
    if not destination.is_relative_to(HERE):
        raise ValueError(f'Path outside project in receipt for {name}.')
    origin = urllib.parse.urlsplit(source['url'])
    if origin.scheme!='https' or origin.hostname not in {
        'calendar.notion.so','www.notion.com',
        'images.ctfassets.net','raw.githubusercontent.com'
    }:
        raise ValueError(f'Unrecognized origin for {name}.')
    request=urllib.request.Request(source['url'],headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    with urllib.request.urlopen(request,timeout=45) as response:
        payload = response.read(64*1024*1024)
    proof(payload,source)
    destination.parent.mkdir(exist_ok=True,parents=True)
    with destination.open('xb') as f:
        f.write(payload)

def fonts(restore):
    for name,weight,soft in [('Stamp',830,34),('Bookface',685,46)]:
        path=HERE/'type'/f'{name}.ttf'
        if path.is_file():
            continue
        if not restore:
            yield path
            continue
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
        f=TTFont(HERE/'type'/'Fraunces-VF.ttf',recalcTimestamp=False)
        axes={'opsz':116,'wght':weight,'SOFT':soft,'WONK':1}
        instantiateVariableFont(f,axes,inplace=True)
        with path.open('xb') as stream:
            f.save(stream)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore',action='store_true',help='Restore missing artwork and type, including static font instances.')
    parser.add_argument('--art-references',action='store_true',help='Include additional official design references.')
    parser.add_argument('--recordings',action='store_true',help='Verify the local original recording checksums offline.')
    a=parser.parse_args()
    for folder in ('cache','prev','out'):
        (HERE/folder).mkdir(exist_ok=True)
    refs=json.loads((HERE/'manifest.json').read_text('utf8'))
    sources=refs['inputs']
    if a.art_references:
        sources.update(refs['visual_references'])
    missing=[]
    verified=0
    for name,source in sources.items():
        path=HERE/name
        if name.startswith('audio/'):
            if a.recordings:
                if path.is_file():proof(path.read_bytes(),source)
                else:missing.append(path)
            elif not path.is_file():continue
            else:proof(path.read_bytes(),source)
        elif path.is_file():
            proof(path.read_bytes(),source)
        elif a.restore:
            print(f'Fetching {name}',flush=True)
            retrieve(name,source)
        else:
            missing.append(path)
        verified+=1
    if not missing:
        missing.extend(fonts(a.restore))
    for f in ('Book.ttf','Heavy.ttf','Strong.ttf','Text.ttf'):
        asset=HERE.parent/'assets'/f
        if not asset.is_file():
            missing.append(asset)
    if missing:
        for path in missing:
            print(f'Missing {path}',file=sys.stderr)
        raise SystemExit('See README.md for shared fonts and rights-cleared local audio.')
    print(f'{verified} checksums verified. Typesetting assets present.')

if __name__=='__main__':
    main()

