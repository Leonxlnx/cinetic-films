"""Verify the program by running all three revisions on disk.

The output SVGs include only filled paths, linear gradients and SVG animation.
No external style, font, script, image or network access is needed.
"""
from pathlib import Path
import tempfile,hashlib,subprocess,sys,json,shutil,re
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from paper import edge,fan,path,print_svg
import pleat
TITLES=['before','between','after']
COUNTS=[(6,6),(12,6),(12,12)]
SVG='{http://www.w3.org/2000/svg}'

def check(raw,top,bottom):
    assert raw==print_svg(fan(top),pleat.leaf,fan(bottom),pleat.iris)
    root=ET.fromstring(raw)
    assert root.tag==SVG+'svg'
    assert root.get('viewBox')=='0 0 1920 1080'
    allowed={'svg','title','rect','linearGradient','stop','animate','path'}
    assert all(n.tag.removeprefix(SVG) in allowed for n in root.iter())
    paths=root.findall(SVG+'path')
    ids={node.get('id') for node in root.findall(SVG+'linearGradient')}
    assert len(paths)==len(ids)==2*(top+bottom)
    for p in paths:
        match=re.fullmatch(r'url\(#(p(-?1)_(\d+)_(\d+))\)',p.get('fill'))
        assert match and match.group(1) in ids
        side,i,half=map(int,match.groups()[1:])
        u,v=fan(top if side<0 else bottom)[i][half:half+2]
        ab=[path(edge(u,side,k),edge(v,side,k)) for k in (0,1)]
        assert p.get('d')==ab[0]
        animation=p.find(SVG+'animate')
        assert animation.get('values').split(';')==[ab[0],ab[0],ab[1],ab[1],ab[0]]
    animated=list(root.iter(SVG+'animate'))
    assert len(animated)==len(paths)*5
    for cmd in animated:
        assert cmd.get('dur')=='8s' and cmd.get('repeatCount')=='indefinite'
        assert cmd.get('keyTimes')=='0;.19;.5;.71;1'
        assert len(cmd.get('keySplines').split(';'))==4
    return dict(top=top,bottom=bottom,faces=len(paths),motions=len(animated),
                sha256=hashlib.sha256(raw.encode('utf8')).hexdigest())

def run():
    out=ROOT/'extras'
    out.mkdir(exist_ok=True)
    (ROOT/'research').mkdir(exist_ok=True)
    stats={}
    script=(ROOT/'pleat.py').read_text('utf8')
    for n,key in [(7,'top'),(23,'bottom')]:
        assert script.splitlines()[n-1]==f'{key} = fan(12)'
    for name in ('pleat.py','paper.py'):shutil.copyfile(ROOT/name,out/name)
    with tempfile.TemporaryDirectory(dir=ROOT/'research') as scratch:
        tmp=Path(scratch)
        shutil.copyfile(ROOT/'paper.py',tmp/'paper.py')
        for name,(u,v) in zip(TITLES,COUNTS):
            budget(ROOT)
            rev=script.replace('top = fan(12)',f'top = fan({u})').replace('bottom = fan(12)',f'bottom = fan({v})')
            target=tmp/'pleat.py'
            target.write_text(rev,'utf8')
            subprocess.run([sys.executable,'-B',str(target)],check=True,cwd=tmp)
            raw=target.with_suffix('.svg').read_text('utf8')
            stats[name]=check(raw,u,v)
            (out/(name+'.svg')).write_bytes(raw.encode('utf8'))
    print(json.dumps(stats,indent=2))
    (ROOT/'research/print-verification.json').write_text(json.dumps(stats,indent=2),'utf8')

if __name__=='__main__':run()
