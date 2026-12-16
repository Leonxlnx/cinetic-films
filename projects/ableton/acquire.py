"""Prepare the display type, mark and CC0 kit in this working folder.
The commercial recording and effects can only be verified as local files.
"""
from pathlib import Path
import io,json,hashlib,requests,tempfile
from bs4 import BeautifulSoup
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
ROOT=Path(__file__).parent
A=ROOT/'assets'
R=ROOT/'refs'
def checked(dest,url,digest=None):
    if not dest.is_file():
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            t=Path(tmp)/dest.name
            with requests.get(url,timeout=45,stream=True) as resp:
                resp.raise_for_status()
                if not resp.url.startswith('https://'):raise ValueError(resp.url)
                with t.open('wb') as out:
                    for part in resp.iter_content(262144):out.write(part)
            if digest and hashlib.sha256(t.read_bytes()).hexdigest()!=digest:raise ValueError('Asset changed at '+url)
            t.rename(dest)
    if digest and hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:raise ValueError('Mismatched asset '+str(dest))
def display_font(weight):
    font=TTFont(A/'Jost.ttf',recalcTimestamp=False)
    instantiateVariableFont(font,{'wght':weight},inplace=True)
    data=io.BytesIO()
    font.save(data)
    return data.getvalue()
def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--picture-only',action='store_true',help='Use a separate cleared local score at assembly')
    args=parser.parse_args()
    A.mkdir(exist_ok=True);R.mkdir(exist_ok=True)
    records=json.loads((ROOT/'materials.json').read_text(encoding='utf8'))
    for src,spec in records.items():
        if args.picture_only and src not in ('Jost.ttf','Jost-LICENSE.txt'):
            continue
        print('Checking',src)
        if src in ('Jost.ttf','Jost-LICENSE.txt','unruly.zip'):
            checked(A/src,spec['url'],spec['sha256'])
            continue
        file=A/src
        if not file.is_file():
            raise FileNotFoundError('This mix requires the locally cleared recording '+src+
                '. Use --picture-only with a separate local score if unavailable.')
        if hashlib.sha256(file.read_bytes()).hexdigest()!=spec['sha256']:
            raise ValueError('Local audio differs from the original mix input '+src)
    for weight in (500,620,740):
        target=A/f'Jost{weight}.ttf'
        if target.is_file():continue
        # Keep the source head timestamp. A cold rebuild has the same font bytes.
        data=display_font(weight)
        with tempfile.TemporaryDirectory(dir=A) as tmp:
            t=Path(tmp)/target.name
            t.write_bytes(data)
            t.rename(target)
    # Fetch only the official mark for the final frame. Reference stills are optional.
    origin=json.loads((ROOT/'reference.json').read_text(encoding='utf8'))['mark.svg']
    mark_file=R/'mark.svg'
    if not mark_file.exists():
        r=requests.get(origin['url'],timeout=25)
        r.raise_for_status()
        soup=BeautifulSoup(r.content,'html.parser')
        mark=soup.select_one('svg[aria-label="Logo Ableton"]')
        if not mark:raise RuntimeError('Ableton changed its navigation. Check the original mark on ableton.com.')
        svg=str(mark).replace('viewbox=','viewBox=')
        if 'viewBox="0 0 45 21"' not in svg:raise RuntimeError('Verify current Ableton mark geometry before rebuilding.')
        if hashlib.sha256(svg.encode('utf8')).hexdigest()!=origin['sha256']:
            raise RuntimeError('The official SVG has changed. Check the mark before replacing it.')
        mark_file.write_bytes(svg.encode('utf8'))
    if hashlib.sha256(mark_file.read_bytes()).hexdigest()!=origin['sha256']:
        raise RuntimeError('The local mark no longer matches the reference receipt.')
if __name__=='__main__':main()

