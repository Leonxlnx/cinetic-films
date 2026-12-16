"""Recompute the original absolute frame times independently of checkpoint order."""
from argparse import ArgumentParser
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1]
a=ArgumentParser()
a.add_argument('folder',type=Path)
a.add_argument('out',type=Path)
p=a.parse_args()
sys.path[:0]=[str(p.folder/'frozen-source'),str(root)]
from common import *
from segments import fingerprint
from render import Stage
from edit import frame,shutter
from verify_frames import load_frame,compare
receipt=json.loads((p.folder/'receipt.json').read_text(encoding='utf-8'))
inputs=receipt['settings']
if inputs['source']!=fingerprint(p.folder/'frozen-source'):raise ValueError('Frozen renderer changed.')
indices=set()
for section in receipt['sections']:
    a=section['first'];z=section['first']+section['frames']
    indices.update((a,a+1,z-2,z-1))
rows=[]
stage=Stage(inputs['width'],inputs['quality'],inputs.get('vectors','raster'))
try:
    # Render last to first. This also exposes accidental dependence on
    # state carried over from a neighboring time or from a previous chapter.
    for i in sorted(indices,reverse=True):
        guard.budget(root)
        b=i/(inputs['fps']*B)
        n=inputs['samples'] or shutter(b,inputs['quality'])
        fresh=np.frombuffer(stage.photo(frame,b,n),np.uint8).reshape((1080,1920,3))
        original=load_frame(p.folder/'witness'/f'{i:04d}.png')
        delta=cv.absdiff(original,fresh)
        count=int(np.count_nonzero(np.any(delta!=0,axis=2)))
        high=int(delta.max())
        row={'frame':i,'samples':n,'different_pixels':count,'maximum_level_delta':high}
        if count:
            scores,_,_=compare(original,fresh)
            row.update(scores)
        rows.append(row)
        if len(rows)%10==0:print(f'Independent frame {i}, {len(rows)} of {len(indices)} checked.',flush=True)
finally:stage.close()
totals={'source':inputs['source'],'frames_checked':len(rows),
        'identical':sum(m['different_pixels']==0 for m in rows),
        'largest_difference':max(m['maximum_level_delta'] for m in rows)}
record={'summary':totals,'zero_based_frames':sorted(rows,key=lambda x:x['frame'])}
p.out.write_text(json.dumps(record,indent=2),encoding='utf-8')
print(totals,flush=True)
