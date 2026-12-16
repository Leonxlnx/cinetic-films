"""Verify licensed local media for Give It Time. --download only restores public Earth textures."""
from pathlib import Path
import argparse, sys, json, shutil, tempfile, hashlib, urllib.request

ROOT = Path(__file__).resolve().parent
cache = ROOT.parent / 'work'


def verify(p, item):
    with p.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != item['sha256']:
            raise ValueError(f'Checksum differs from the original render for {p.name}. Left existing files untouched.')


def material(p, item, download):
    if p.is_file():
        return verify(p, item)
    if p.parent.name == "sound":
        raise FileNotFoundError(f'Local recording {p.name} is absent. Use the finished mix or cleared local media.')
    if not item.get('url'):
        raise FileNotFoundError(f'Local asset {p.name} is missing. Supply the original from your licensed desktop installation.')
    p.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=p.parent) as tmp:
        f=Path(tmp)/p.name
        if (cache/p.name).is_file():
            shutil.copyfile(cache/p.name,f)
        elif download:
            with urllib.request.urlopen(item['url'],timeout=60) as source, f.open('wb') as dest:
                if not source.url.startswith('https://'):
                    raise ValueError('Non-HTTPS redirect')
                shutil.copyfileobj(source,dest)
        else:
            raise FileNotFoundError(f'{p} missing. Use --download to restore online sources.')
        verify(f,item)
        f.rename(p)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--download',action='store_true')
    parser.add_argument('--picture-only',action='store_true',help='Skip recording checks for an existing local score.')
    args=parser.parse_args()
    cache.mkdir(exist_ok=True)
    n=errors=0
    for where, data in [('assets','materials.json'),('sound','recordings.json')]:
        if where == 'sound' and args.picture_only:
            continue
        for name, item in json.loads((ROOT/data).read_text(encoding='utf-8')).items():
            try:
                material(ROOT / where / name, item, args.download and where == "assets")
                n+=1
            except (OSError,ValueError) as e:
                print(e,file=sys.stderr)
                errors+=1
    if not Path('C:/Windows/Fonts/consola.ttf').is_file():
        print('Consolas unavailable. Set its location in art.face() before rendering.',file=sys.stderr)
        errors+=1
    print(f'{n} assets verified. {errors} issues.')
    return int(errors>0)


if __name__=='__main__':
    sys.exit(main())
