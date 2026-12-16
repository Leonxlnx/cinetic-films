"""Read the changing Steps value from the decoded turquoise edge.
This complements tests/reader.py, which inspects individual letter interiors.
"""
from pathlib import Path
import sys,json,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import poster
import rhythms as r
from clockwork import FPS,T,TRIM,detents
from paths import guard,ROOT,C,F,np,cv

def read(frame,image):
    b=frame/(T*FPS)
    gate=r.exposed_gate(b)[0]
    x,y=gate.map((590.,r.row_y(1)))
    # Stay above the digits and pointer while the camera is zooming in.
    band=np.asarray(image)[round(y-9.78*gate.z):round(y-8.04*gate.z)]
    left=round(x)
    right=round(x+54.*gate.z)
    a=band[:,left:right].astype('f')
    sat=(a[:,:,1]+a[:,:,2])*.5-a[:,:,0]
    profile=np.median(sat,axis=0)
    width=int(np.count_nonzero(profile>88.))
    value=1+int(round(15.*width/(right-left)))
    tile=image.crop((round(x)-5,round(y-12.4*gate.z),right+5,round(y+12.4*gate.z)))
    expected=r.span(r.display_beat(b),1)
    return dict(frame=frame,screen=value,calculated=expected,teal=width,field=right-left),np.asarray(tile)

def scrub(path,start,label):
    instants=[round(b*T*FPS) for b in detents(TRIM,9)]
    indices=list(range(instants[0]-3,instants[-1]+4))
    result=[];panels={}
    for i,img in poster.selected(path,[f-start for f in indices]):
        guard.budget(ROOT)
        values,raw=read(i+start,img)
        result.append(values)
        panels[i+start]=raw
    starts=[d['frame'] for i,d in enumerate(result) if i and d['screen']!=result[i-1]['screen']]
    board=[]
    for f in instants:
        row=[]
        for j in [f-1,f,f+1]:
            p=panels[j][:,:,::-1]
            h,w=p.shape[:2]
            tile=np.full((139,234,3),23,'u1')
            x=(234-w)//2
            tile[4:4+h,x:x+w]=p
            v=next(d['screen'] for d in result if d['frame']==j)
            cv.putText(tile,f'{j}    /   {v}',(18,122),cv.FONT_HERSHEY_DUPLEX,.46,(163,193,221),1,cv.LINE_AA)
            row.append(tile)
        board.append(np.hstack(row))
    cv.imwrite(str(F/f'scrub-{label}.png'),np.vstack(board))
    summary=dict(detents=instants,decoded=starts,measurements=result)
    (C/f'scrub-{label}.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    print('Detents',instants,'measured',starts,flush=True)
    assert starts==instants and all(d['screen']==d['calculated'] for d in result)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--movie',default='final.mp4')
    args.add_argument('--start',type=int,default=0)
    args.add_argument('--tag',default='final')
    opts=args.parse_args()
    scrub(ROOT/opts.movie,opts.start,opts.tag)

