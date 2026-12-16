from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D.parent))
import guard;guard.gentle(); guard.budget(D,10)
sys.path.insert(0,str(D.parents[1]/'work/nine'))
import detail
cuts={
 4:[(21,36,1),(54,64,1),(79,99,1)],
 6:[(115,145,1),(287,317,2),(387,407,2)],
 7:[(60,85,1),(132,152,1),(364,384,2)],
 8:[(208,228,1),(290,305,1),(394,415,1)],
 9:[(99,114,1),(223,233,1),(566,581,1),(595,605,1)],
}
for k,ranges in cuts.items():
 t=detail.view(str(k)); F=t['info']['fps']
 nums=list(range(0,len(t['data']),round(F/3)))
 detail.sheet(str(k),[nums],width=172,cols=6,target=D/f'scratch/overview{k}.jpg')
 detail.inspect(str(k),ranges)
 detail.sheet(str(k),ranges,width=175,cols=5,target=D/f'scratch/join{k}.jpg')
