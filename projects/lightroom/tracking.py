"""Measure the moving optical gaps in the projected SKY engraving."""
from lift import *
import argparse
class Test:
    def __init__(self):self.opts={}
    def begin(self,camera,**opts):self.view=camera
    def summit(self):pass
def run(tag='tracking-a',start=33,end=156):
    lens=Device(768)
    scene=Lift.__new__(Lift)
    scene.lens=lens;scene.summit=Test();scene.type=Headline(lens)
    send(scene.type.p,proofFlags=1)
    rows=[];holds=[]
    def gap(a,b):
        if not (a.any() and b.any()):return None
        dist=cv.distanceTransform(np.uint8(~a),cv.DIST_L2,5)
        return round(max(0.,float(dist[b].min())-1.)*.5,2)
    for k in range(start,end):
        budget(ROOT)
        lens.begin()
        scene.open(k/60.,k/60.,design=3)
        seen=np.frombuffer(lens.plate.read(components=3),'u1').reshape(lens.height,lens.width,3)
        colored=seen>127
        mono=np.all(colored,axis=2)
        a,b,c=np.moveaxis(colored&~mono[:,:,None],-1,0)
        values=dict(frame=k,sk=gap(a,b),ky=gap(b,c),lead=gap(a,mono))
        rows.append(values)
        if 62<=k<=143:holds.append(values)
        if k in [39,54,76,108,140]:
            cv.imwrite(str(ROOT/'research'/f'{tag}-{k}.png'),seen[:,:,::-1])
    summary={}
    for key in ('sk','ky','lead'):
        valid=[x for x in holds if x[key] is not None]
        lo=min(valid,key=lambda q:q[key])
        summary[key]=dict(minimum=lo[key],frame=lo['frame'],median=float(np.median([q[key] for q in valid])))
    print(summary,flush=True)
    (ROOT/'research'/(tag+'.json')).write_text(json.dumps(dict(width=384,holds=summary,frames=rows),indent=2),'utf8')
if __name__=='__main__':run(sys.argv[1])
