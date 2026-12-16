"""Verify the extracted text source and run the three clean SVG revisions."""
from pathlib import Path
import tempfile,hashlib,sys,subprocess,json,shutil,os

def check(root):
    root=root.resolve()
    receipt=json.loads((root/'receipt.json').read_text('utf8'))
    for name,target in receipt['files'].items():
        local=(root/name).resolve()
        if not local.is_relative_to(root):raise ValueError(name)
        raw=local.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=target:raise ValueError('Different file '+name)
        if name.endswith('.py'):compile(raw,name,'exec')
    print(len(receipt['files']),'source, credit and measurement files verified',flush=True)
    kit=root/'projects/copilot/extras'
    source=(kit/'pleat.py').read_text('utf8')
    with tempfile.TemporaryDirectory(dir=root) as spot:
        temp=Path(spot)
        shutil.copyfile(kit/'paper.py',temp/'paper.py')
        cases=[('before',6,6),('between',12,6),('after',12,12)]
        for label,x,y in cases:
            text=source.replace('top = fan(12)',f'top = fan({x})').replace('bottom = fan(12)',f'bottom = fan({y})')
            script=temp/'pleat.py'
            script.write_text(text,'utf8')
            subprocess.run([sys.executable,'-B',str(script)],check=True,cwd=temp)
            raw=script.with_suffix('.svg').read_text('utf8')
            if raw!=(kit/(label+'.svg')).read_text('utf8'):raise ValueError(label)
            print(label,x,y,'matches',flush=True)
if __name__=='__main__':check(Path(__file__).resolve().parent)
