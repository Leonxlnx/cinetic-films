"""Read the selected mark from the decoded film at phone and native scale."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from sheets import open_frames, SOURCES, sheet
from readings import tile
from build import sha,save,read
import numpy as np

MOMENTS=[
    [2086,2112,2133,2138,2149,2159],
    [2176,2184,2209,2238,2255,2266],
    [2275,2281,2284,2288,2292,2295],
    [2298,2302,2311,2314,2334,2362],
]

def run():
    guard.budget(D,10)
    r=read(D/'reports'/'edition.json')
    SOURCES['previous']=('earlier/final.mp4',0)
    assert sha(D/SOURCES['previous'][0])==r['master']['previous_sha256']
    points=[p for group in MOMENTS for p in group]
    for key in ['master','preview']:
        assert sha(D/SOURCES[key][0])==r[key]['sha256']
    films=['previous','master','preview']
    captions=['Earlier','Selected','Selected preview']
    images={k:open_frames(k,points,320) for k in films}
    for i,group in enumerate(MOMENTS,1):
        tile(f'selection-{i}',[[(images[k][f],f'{f}   {label}') for k,label in zip(films,captions)]
                              for f in group])
    sheet('master','freehand-detail',[2138,2151,2159,2170,2184,2209,2255,2272],1920,2,(575,553,614,384))
    sheet('master','print-detail',[2284,2288,2292,2294,2295,2297,2299,2302,2305,2310],1920,2,(1004,429,478,355))
    deltas=[]
    for f in points:
        first=np.asarray(images['previous'][f],dtype=float)
        last=np.asarray(images['master'][f],dtype=float)
        preview=np.asarray(images['preview'][f],dtype=float)
        deltas.append(dict(position=f,previous_mean_abs=round(float(np.mean(abs(first-last))),4),
                           preview_mean_abs=round(float(np.mean(abs(preview-last))),4)))
    save(D/'reports'/'selection.json',dict(master=r['master']['sha256'],preview=r['preview']['sha256'],
            points=points,phone_size=[320,180],decoded_rgb_comparison=deltas))
    print('Selection boards',len(points),'frames from each file',flush=True)

if __name__=='__main__':run()
