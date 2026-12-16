"""Small crops at the worst local pre-encode error of each earlier exposure."""
import sys,json
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE.parent))
import guard
guard.gentle()
from PIL import Image,ImageChops,ImageStat
from argparse import ArgumentParser

def crop(path,center,w,h):
    with Image.open(path) as raw:
        x=max(0,min(raw.width-w,round(center[0]-w*.5)))
        y=max(0,min(raw.height-h,round(center[1]-h*.5)))
        return raw.crop((x,y,x+w,y+h)).convert('RGB')
def view(dir,which,fields,name,w=401,h=157):
    bunch=[]
    for f in which:
        if f not in fields:continue
        row=fields[f]
        if 'error_prior' not in row:continue
        guard.budget(BASE)
        z=row['error_prior']['focus']
        group=[]
        for suffix in ('-old','','-dense'):
            path=dir/f'{f}{suffix}.png'
            if not path.exists():raise FileNotFoundError(path)
            group.append(crop(path,z,w,h))
        bunch.append(group)
    if not bunch:return
    im=Image.new('RGB',(3*(w+2)+1,len(bunch)*(h+2)+1),(29,27,25))
    for j,row in enumerate(bunch):
        for i,pic in enumerate(row):im.paste(pic,(2+i*(w+2),2+j*(h+2)))
    im.save(dir/f'{name}.png',compress_level=2)
def proof(path,chosen):
    data=json.loads((path/'native.json').read_text(encoding='utf-8'))
    fields={int(k):v for k,v in data['frames'].items()}
    report=[]
    for f,row in fields.items():
        if 'error' not in row:continue
        now=row['error']
        prior=row.get('error_prior',{})
        entry=[f,row['n'],round(row['exposure_s'],3),prior.get('block_mean'),now['block_mean'],
              prior.get('p99'),now['p99'],prior.get('exceed_8'),now['exceed_8'],now['raw_peak']]
        report.append(entry)
    print(len(fields),'exposures sampled')
    print('f taps time block_old new p99_old new over8_old new peak')
    for item in report:
        if chosen and item[0] not in chosen:continue
        if item[3] is not None or item[-1]>=7 or item[4]>.13:print(*item)
    print('Largest mean of a 104 x 88 region',max(report,key=lambda q:q[4]))
    groups=[[274,1449,330,182,2070],[1281,325,1431,535,498,537],[2449,2067,732,2233,363,1220],[2209,2482,507]]
    if chosen:groups=[chosen]
    for j,group in enumerate(groups):
        view(path,group,fields,'selection' if chosen else f'focus-{j}')
def joins(path):
    data=json.loads((path/'joins.json').read_text(encoding='utf-8'))
    for t,b in data.items():
        if b['peak']>5 or b['mean']>.001:print(t,*b.values())
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('stem',default='print-a',nargs='?')
    a.add_argument('--frames',type=int,nargs='+')
    a.add_argument('--joins',action='store_true')
    p=a.parse_args()
    folder=BASE/'scratch'/p.stem
    if p.joins:joins(folder)
    else:proof(folder,p.frames)
