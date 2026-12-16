"""Static comparison and clearance checks for the export gesture."""
from linked import *

def measure(version=0):
    # The toolbar and its confirmation stay outside the moving artwork.
    items=[]
    largest=0.
    previous=None
    for i in range(1920*4,2005*4):
        t=i/4
        s,q,w,v=places=[export_slot(t,k,version)for k in (STORY,SQUARE,WIDE,AVATAR)]
        margins=(w.x-s.right,q.x-s.right,v.x-q.right,q.y-w.bottom,v.y-w.bottom,
                 min(r.y for r in places)-108,904-max(r.bottom for r in places))
        items.append((min(margins),t,margins))
        if previous:
            largest=max(largest,max(4*hypot(p.x-r.x,p.y-r.y)for p,r in zip(previous,places)))
        previous=places
    tight=min(items,key=lambda q:q[0])
    guides=[min(n)for n in zip(*(q[2]for q in items))]
    return dict(minimum=round(tight[0],3),frame=tight[1],max_speed=round(largest,4),
                clearances=[round(a,2)for a in guides])
def inspect_zip():
    result={}
    for q,(a,b) in RESTORE.items():
        w=[dressing(n/4,q)[0].wave for n in range(4*a,4*b+1)]
        assert w[0]==0 and w[-1]==1 and all(u<v for u,v in zip(w,w[1:]))
        result[q.id]=[a,b]
    return result
def compare():
    # A single static pose, recorded once per illustration, shown against
    # the two proposed spacings. Painting is independent of placement.
    t=1962
    s,c=dest(1280,1444,0xd7d5d3)
    records={}
    for q,b in OUTPUT.items():
        capture=sk.PictureRecorder()
        canvas=capture.beginRecording(sk.Rect.MakeWH(W,H))
        assembly(canvas,q,t,b,Cobalt,3)
        records[q]=capture.finishRecordingAsPicture()
    for i in (0,1):
        print(i,measure(i))
        with move(c,0,724*i,2/3),cropped(c,0,0,W,H):
            rr(c,0,0,W,H,0,bp.BACKGROUND)
            for q,b in OUTPUT.items():
                dest_=export_slot(t,q,i)
                with move(c,dest_.x-b.x,dest_.y-b.y):c.drawPicture(records[q])
            spotlight(c,t)
            export_bar(c,t)
    write_snapshot(s,D/'proof/export-options.png')
    print(inspect_zip())
if __name__=='__main__':compare()
