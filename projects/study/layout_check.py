"""Independent measurements of the shared edge and of the typeset lines.

All positions are measured in 1920 × 1080 coordinates before the shutter.
The moving proof has a separate geometric test in dissection.py.
"""
from pathlib import Path
import json,sys,math
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent))
import guard
guard.gentle()
import incipit,conversation as ui,chat,order,mint,recall,measure,edge,openbook
from paper import S,guard,PROJECT,textshape,boxshape,shape,transform,width
from clockwork import FPS,EXPOSURE,COUNT

def project(pt,origin,u,theta=0.):
    x,y=pt
    a=math.radians(theta)
    c=math.cos(a);s=math.sin(a)
    return origin[0]+u*(x*c-y*s),origin[1]+u*(x*s+y*c)
def subtract(a,b):return a[0]-b[0],a[1]-b[1]
def distance(p,q):return math.hypot(*subtract(p,q))

def register_edge():
    # The right-hand 5 is on the interior of a tilted white square.
    # Check it through the reversal into the black face of the numeral.
    poses=3001
    max_error=0.
    parallel=0.
    margins=[]
    for i in range(poses):
        t=9.632+(11.392-9.632)*i/(poses-1)
        x,y,u,theta=measure.track(t)
        def square(q):return project(q,(x,y),u,theta)
        def four(q):
            return project(subtract(q,measure.COUNTER[0]),(x,y),u/measure.FOUR_UNIT,theta)
        a=project((1.75,0.),(-3.5,-3.5),1.,measure.EAR)
        b=square(a)
        c=four(measure.FIVE_ORIGIN)
        max_error=max(max_error,distance(b,c))
        p,q=square((-3.,0.)),square((.0,-4.))
        parallel=max(parallel,distance(p,four(measure.COUNTER[1])),distance(q,four(measure.COUNTER[2])))
        # Cover the full ink box of 5, even where it reverses colour.
        h=.842*u
        ink=measure.band(5)
        x0,y0,w,d=boxshape(ink)
        for cx in (x0,x0+w):
            for cy in (y0,y0+d):
                px,py=project((cx,cy),c,h,theta+edge.TURN)
                margins.append(min(px,py,1920.-px,1080.-py))
    x,y,u,angle=measure.track(12.4)
    if (x,y,u,angle)!=edge.PIVOT:raise AssertionError('The return missed its anchor.')
    initial=edge.token(36.626)
    if distance(initial,measure.four_xy(*measure.FIVE_ORIGIN))>1.e-7:raise AssertionError('The cut slipped.')
    assert max_error<1.e-7 and parallel<1.e-7
    assert min(margins)>0.
    x,y,z,a,v=incipit.lens(1.47)
    assert a==0. and v==0.
    centre=(x-z*incipit.DOT_X,y-z*incipit.DOT_Y)
    drift=distance(centre,measure.ORIGIN)
    assert z==measure.FOUR_SCALE and drift<1.e-7
    # In the strip's local coordinates, the original inner diagonal is
    # y = 90 and the outer side y = -90, over the complete travelling cut.
    uv=lambda pt:project(subtract(pt,measure.FIVE_ORIGIN),(.0,.0),1.,-edge.TURN)
    inner=list(map(uv,measure.COUNTER[1:]))
    outer=list(map(uv,[measure.FOUR_RING[-1],measure.FOUR_RING[0]]))
    assert max(abs(p[1]-90.) for p in inner)<1.e-7
    assert max(abs(p[1]+90.) for p in outer)<1.e-7
    assert min(p[0] for p in inner)<-edge.SPAN and max(p[0] for p in inner)>edge.SPAN
    assert min(p[0] for p in outer)<-edge.SPAN and max(p[0] for p in outer)>edge.SPAN
    return dict(poses=poses,maximum_5_centre_error=max_error,maximum_shared_edge_error=parallel,
                minimum_5_ink_box_margin=min(margins),opening_registration_error=drift,
                local_inner_edge=inner,local_outer_edge=outer,printed_origin=centre,
                printed_scale=z,printed_unit=u,travelling_strip_width=2.*edge.SPAN*z)

def ruling():
    # Verify both sets of opening strips at 20 samples per frame.
    duration=mint.MINT-order.SLIT
    poses=math.ceil(duration*FPS*20)+1
    smallest=999.
    settled=[]
    for side in range(2):
        for j in range(poses):
            t=order.SLIT+duration*j/(poses-1)
            row=list(order.rules(t,118.,side))
            assert len(row)==8
            for first,second in zip(row,row[1:]):
                gap=second[0]-first[0]-.5*(first[2]+second[2])
                smallest=min(smallest,gap)
                assert first[1]>0 and first[2]>0 and 0.<=first[3]<=1.
        for j,(x,h,w,alpha) in enumerate(row):
            assert abs(x-118.*(j-3.5))<1.e-7 and abs(h-413.)<1.e-7
        settled.append([q[0] for q in row])
    assert smallest>=-1.e-7
    return dict(poses=poses,final_pitch=118.,positions=settled,minimum_strip_gap=smallest,
                attacks=list(order.RULING))

def printed_bounds(line,key,ls,x,y,z,em,base=.349):
    a=shape(line,key,ls)[0]
    q=transform(a,x,y+base*em*z,em*z/2048.)
    x,y,w,h=boxshape(q)
    return x,y,x+w,y+h

def caret_gaps():
    # Inspect the moving leading edge, not just the finished lines. In
    # particular the close side bearings of W, y and t need clear paper.
    readings={}
    def inspect(group,f,mode,string,x,y,z,origin):
        caret=x+(chat.after(string,mode)-origin)*z
        left=caret-2.5*z
        ink=printed_bounds(string,'Text',-.017,
                           x+((591. if mode else 295.)-origin)*z,y,z,63.,.367)
        edge=min(left,1920.-caret-2.5*z)
        if edge<0:
            # The camera has left the line and is travelling to Send.
            if group=='Question' and f>496:return
            raise AssertionError((group,string,f,edge))
        clearance=left-ink[2]
        assert clearance>0,(group,string,f,clearance)
        row=readings.setdefault(group,dict(count=0,least_gap=1.e6,margin=1.e6))
        if clearance<row['least_gap']:
            row.update(least_gap=clearance,at_frame=f,prefix=string)
        row['margin']=min(row['margin'],edge)
        row['count']+=1
    for f in range(ui.AT[0],ui.CHOOSE):
        inspect('At sign',f,False,'@study'[:sum(f>=a for a in ui.AT)],
                *ui.lens(f/FPS),ui.X0)
    for f in range(ui.INPUTS[0][0],ui.SEND):
        inspect('Question',f,True,ui.text_at(f,ui.INPUTS),*ui.lens(f/FPS),ui.X0)
    for f in range(1198,1257):
        inspect('Area',f,True,recall.RUN+ui.text_at(f,recall.K0),
                *recall.view(f/FPS),recall.SOURCE)
    for f in range(2304,2336):
        inspect('Length',f,True,edge.BEGIN+ui.text_at(f,edge.KEYS),
                960.,540.,edge.U_A,edge.MID)
    assert abs(edge.CARET-(960.+edge.U_A*(chat.after(edge.STUDENT[:-1])-edge.MID)))<1.e-6
    return readings

def dialogue():
    # Count only complete frames. A word already in progress is excluded.
    rows=[]
    def add(text,lo,hi,boxes):
        assert len(boxes)==hi-lo
        margin=min(min(x0,y0,1920.-x1,1080.-y1) for x0,y0,x1,y1 in boxes)
        assert margin>.0,(text,margin)
        height=[b[3]-b[1] for b in boxes]
        small=[h*390./1920. for h in height]
        rows.append(dict(text=text,first=lo,last=hi-1,whole_frames=hi-lo,
                         seconds=(hi-lo)/FPS,minimum_margin=margin,
                         minimum_ink_height=min(height),minimum_at=lo+height.index(min(height)),
                         maximum_at=lo+height.index(max(height)),
                         projected_ink_height_at_390px=[min(small),max(small)]))
    lo=ui.AT[-1];hi=ui.CHOOSE
    boxes=[]
    for f in range(lo,hi):
        x,y,z=ui.lens(f/FPS)
        boxes.append(printed_bounds('@study','Text',-.017,x,y,z,63.,.367))
    add('@study',lo,hi,boxes)
    boxes=[]
    lo=ui.INPUTS[-1][0]
    for f in range(lo,ui.SEND):
        x,y,z=ui.lens(f/FPS)
        box=printed_bounds(chat.PROMPT,'Text',-.017,x+(591.-ui.X0)*z,y,z,63.,.367)
        if box[0]<0 or box[2]>1920.:break
        boxes.append(box)
    add(chat.PROMPT,lo,lo+len(boxes),boxes)
    complete=[]
    for f in range(470,518):
        x,y,z=ui.lens(f/FPS)
        if x+(86.-ui.X0)*z>=42. and x+(2574.-ui.X0)*z<=1878.:complete.append(f)
    for words,marks,level in [(chat.FIRST,ui.GUIDE1,ui.Y1),(chat.ASK,ui.GUIDE2,ui.Y2)]:
        lo=marks[-1][0]+3
        hi=math.ceil(ui.STAGE_A*FPS)
        boxes=[]
        for f in range(lo,hi):
            x,y,z=ui.lens(f/FPS)
            boxes.append(printed_bounds(words,'Text',ui.KERN,x+(ui.LEFT-ui.X0)*z,
                         y+(level-ui.Y0)*z,z,ui.TYPE_SIZE))
        add(words,lo,hi,boxes)
    lo=recall.K0[-1][0];hi=recall.ENTER
    boxes=[]
    for f in range(lo,hi):
        x,y,z=recall.view(f/FPS)
        boxes.append(printed_bounds(chat.REPLY,'Text',-.017,
                          x+(recall.INPUT-recall.SOURCE)*z,y,z,63.,.367))
    add(chat.REPLY,lo,hi,boxes)
    # One square uses a heavier ink. Use the actual advance of those
    # two words, including their trailing space, to place the last word.
    hi=math.ceil(recall.READY*FPS)
    second=[]
    for k in range(2):
        lo=(recall.K1 if not k else recall.K3)[-1][0]+3
        boxes=[]
        for f in range(lo,hi):
            x,y,z=recall.view(f/FPS)
            tx=x+(ui.LEFT-recall.SOURCE)*z
            ty=y+((recall.TOP if not k else recall.BEND)-recall.ANCHOR[1])*z
            if not k:
                box=printed_bounds(recall.LINE_1,'Text',ui.KERN,tx,ty,z,ui.TYPE_SIZE)
            else:
                a=printed_bounds(recall.LINE_2,'Semibold',ui.KERN,tx,ty,z,ui.TYPE_SIZE)
                b=printed_bounds(recall.LINE_3,'Text',ui.KERN,
                    x+(recall.START-recall.SOURCE)*z,ty,z,ui.TYPE_SIZE)
                assert a[2]<b[0]
                second.append(b[0]-a[2])
                box=a[0],min(a[1],b[1]),b[2],max(a[3],b[3])
            boxes.append(box)
        add(recall.LINE_2+recall.LINE_3 if k else recall.LINE_1,lo,hi,boxes)
    lo=edge.KEYS[-1][0];hi=math.ceil(openbook.SEND*FPS)
    x=960.+edge.U_A*(edge.X_A-edge.MID)
    box=printed_bounds(edge.STUDENT,'Text',edge.SP_A,x,540.,edge.U_A,edge.EM_A,.367)
    add(edge.STUDENT,lo,hi,[box]*(hi-lo))
    return dict(whole_composer_frames=complete,complete_lines=rows,
                smallest_space_after_square=min(second),
                answer_on_board_s=[24.+11.638,edge.START],
                first_final_frame=math.ceil(openbook.FINAL*FPS),
                final_hold_frames=COUNT-math.ceil(openbook.FINAL*FPS))
def main():
    guard.budget(PROJECT)
    result={'registered_edge':register_edge(),'ruling':ruling(),'dialogue':dialogue(),
            'insertion':caret_gaps()}
    print(json.dumps(result,indent=2,ensure_ascii=True))
    (S/'registration.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
if __name__=='__main__':main()
