from machine import *
import json
orb=[]
for j,(seed,dark,pose,shift,light,t) in enumerate([(0,.68,.02,0.,.042,2.4),(0,.68,.019,77.,.042,2.4),(1,.71,.04,47.,.015,2.56),(3,.69,.038,58.,.021,2.52),(5,.61,-.04,92.,-.055,2.54),(2,.68,.02,116.,.042,2.4)]):
    cfg=dict(time=t,dark=dark,seed=seed,pose=pose,shift=shift,light=light,control=[0,1,0,0])
    orb.append(['orb',cfg]);orb.append(['orb',dict(**cfg,center=[1180,1240],radius=1270)])
def save(name,items,width=482,cols=3,wh=[1280,720],native=[]):
    Path(name+'.json').write_text(json.dumps(dict(name=name,items=items,width=width,cols=cols,wh=wh,native=native),indent=2))
save('orb-b',orb,420,4)
s=json.loads(Path("section_test.json").read_text(encoding="utf-8-sig"))
save('section-b',s['items'][1:5],610,2)
