"""Final static drawings, mechanical traces and musical calibration before rendering."""
from draw import *
from boards import board
from exposure import Lens
import json
from PIL import Image,ImageDraw,ImageFont
def check():
    from export import PLANS,args,source_check
    import evidence
    from clockwork import LEAD,STACK,DRUM_EVENTS
    source_check()
    evidence.sheet()
    required=[j[0]for j in LEAD+STACK]+[28,43,634,672,691,937,956,1598,1695,2512,2527]
    assert set(required).issubset({event[0]for event in evidence.EVENTS})
    for p in PLANS.values():print(p.name,len(args(p)),p.duration,flush=True)
    edit=json.loads((D/'edit.json').read_text('utf-8'))
    spots=json.loads((D/'details.json').read_text('utf-8'))
    assert len(spots)==15 and all(0<=f<2700 and 0<=x<1920 and 0<=y<1080 for f,x,y in spots)
    assert edit[0]['frame']==0 and edit[-1]['readable']==2598
    for a,b in zip(edit,edit[1:]):assert a['frame']<=a['readable']<b['frame']
    print('shots',len(edit),'events',len(evidence.EVENTS),'percussion',len(DRUM_EVENTS))
def listen():
    import evidence as e
    from score import Window
    import stage
    for lo,hi in [(163,351),(1559,1687)]:
        dry=Window(lo,hi).mix()
        for f,action,name,n in e.EVENTS:
            if lo<=f<hi:
                y,h=e.ref(f,name,n)
                aligned=stage.find_hit(dry,y,(f-lo)/60,h)
                print(f,name,aligned,flush=True)
def handoffs():
    # Static full-size crops for the shortest type and communication decisions.
    from contacts import cropgrid
    cropgrid('detailsB',[(100,946,542),(104,946,542),(107,946,542),(118,946,542),
        (143,976,430),(148,976,319),(151,976,294),(180,976,294),
        (295,960,911),(438,960,911),(760,942,433),(1396,960,935),
        (2576,806,543),(2579,806,543),(2582,806,543),(2598,806,543)])
    board('finish.film',[301,352,453,480,519,760,766,774,788,1348,1354,1396,2578,2581,2586,2598],
          'mechanics',432,4)
def gesture():
    from pulse import hinge
    def region(j,t):
        x,y,w,h=hinge(t,j)
        q=np.linspace(-1,1,55)
        points=np.column_stack([x+w*.5*q,y-h*np.sqrt(1.-q*q)]).tolist()
        points.extend(np.column_stack([x-w*.5*q,0*q+y]).tolist())
        return np.float32(points)
    import cv2
    cv2.setNumThreads(1)
    worst=[]
    for t in np.arange(438.,473.01,.25):
        shapes=[region(j,t)for j in range(3)]
        for a,b in zip(shapes,shapes[1:]):
            area,_=cv2.intersectConvexConvex(a,b)
            worst.append((area,float(t)))
    print('Largest overlap of lead key impressions',max(worst))
if __name__=='__main__':
    check();gesture();listen();handoffs()
