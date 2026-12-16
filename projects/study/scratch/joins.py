from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
sys.path.insert(0,str(ROOT))
import guard
guard.gentle()
import film,measure,crossing,squares,harvest,mint,recall,order,conversation,incipit,edge,openbook
from paper import *
import json
from argparse import ArgumentParser
def image(render,t,w):
    guard.budget(PROJECT)
    s,c=sheet(w)
    render(c,t)
    if c.getSaveCount()!=1:raise RuntimeError(render)
    return pixels(s)
def transitions():
    points=[incipit.UI_CUT,order.STAGE_A,order.ELSEWHERE,order.SLIT,mint.MINT,mint.STOP,squares.RELEASE,
            harvest.SUM,recall.READY,23.84,recall.BOARD,30.48,30.869,30.9,31.624,edge.START,37.348,openbook.SEND]
    return points
def report(folder,w):
    folder.mkdir(exist_ok=True)
    data=[]
    for t in transitions():
        a=image(film.draw,t-.0000001,w)
        b=image(film.draw,t+.0000001,w)
        delta=np.abs(a.astype(np.int16)-b).astype(np.uint8)
        row={'time':t,'mean':round(delta.mean().item(),5),'above_12':round((delta>12).mean().item(),6),'above_48':round((delta>48).mean().item(),7),'maximum':int(delta.max())}
        data.append(row);print(row,flush=True)
        if row['mean']>.02 or row['maximum']>56:
            encode(folder/f'{t}.png',np.concatenate((a,b,delta),axis=0))
    (folder/'statistics.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('-w',type=int,default=448)
    p=a.parse_args()
    report(S/f'joins-{p.w}',p.w)
