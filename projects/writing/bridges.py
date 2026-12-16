"""Measure screen-space limits at cuts instead of inferring them from a layout box."""
from movie import *
from receipt import save

class Measured(Resolve):
    def __init__(self):
        # The same contour, texture apron and dot radii as Graph, no graphics needed.
        self.text={}
        self.cue=[]
        for i,k in enumerate(HEADS):
            advance,rings=outline(k)
            dot=rings[-1]
            middle=.5*(dot.max(axis=0)+dot.min(axis=0))+[0.,.302]
            radius=.25*sum(dot.max(axis=0)-dot.min(axis=0))
            dims=ceil(advance*512.+8)/512.
            self.text[i,1]=(None,dims,1.42)
            self.cue.append((None,ceil(advance*532.+8)/532.,1.32,middle,radius))

def project_flat(view,place):
    x,y,z,a=view
    c,s=cos(a),sin(a)
    h=np.array([[c,-s],[s,c]])
    return (np.asarray(place)-np.array([x,y]))@h.T*z+[960.,540.]

def movement(frame):
    # Extent of the shutter footprint in pixels per sample in the menu.
    t=frame/60.
    at=frame/60.-160./360./120.
    end=frame/60.+160./360./120.
    if frame<319:
        raise ValueError(frame)
    if t<6.353:
        x,y,_=forth_info()
        def choose(t):
            u=ease(t,PULL,6.353,1.725)
            z=g.zoom(552./M.FONT,2.25,u)
            return [mix(x,M.W*.5,u),mix(y,M.H*.5,u),z,.029*sin(pi*u)]
    elif t>=30.50:
        choose=output_cam
    else:
        choose=lens
    def grid(view):
        x,y,z,a=view
        c,s=cos(a),sin(a)
        h=np.array([[c,s],[-s,c]])
        offsets=np.array([[i,j]for i in [-953.,0.,953.]for j in [-533.,0.,533.]])
        return offsets@h.T/z+[x,y]
    def data(points):
        distances=np.linalg.norm(project_flat(choose(end),points)-project_flat(choose(at),points),axis=-1)
        return float(np.max(distances))
    edge=data(grid(choose(t)))
    if 900<=frame<932:
        key_text=np.array([[M.POP_X+x,M.POP_Y+y]for x in [18.,29.,35.,80.] for y in [181.,190.]])
        within=project_flat(choose(t),key_text)
        keep=np.abs(within-[960.,540.])<[960.,540.]
        headline=data(key_text[keep.all(axis=1)])
    elif 319<=frame<380:
        x,y,w=forth_info()
        headline=data([(x-w*.5,y),(x+w*.5,y)])
    else:headline=edge
    return dict(frame=frame,shutter_px=edge,subject_px=headline,exposures=samples(t),interval_px=edge/samples(t))

def inspect():
    controls={}
    for start,end in ((319,380),(380,630),(630,900),(900,932),(1830,2031)):
        records=[movement(f) for f in range(start,end)]
        peak=max(records,key=lambda item:item['interval_px'])
        speaker=max(records,key=lambda item:item['subject_px'])
        print(start,end,'peak',peak['frame'],round(peak['shutter_px'],1),round(peak['interval_px'],2),
              'max on subject',speaker['frame'],round(speaker['subject_px'],1))
        controls[str(start)]=dict(records=records,peak=peak,subject=speaker)
    ink=Measured()
    transitions=[]
    view=output_cam(30.50)
    for i,word in enumerate(HEADS):
        p,z=ink.position(4.25,i)
        bullet,r,_,_=ink.point(4.25,i)
        after=project_flat(view,(M.BULLET_X,M.BULLET_Y+i*M.LH))
        gap=np.linalg.norm(p-after)
        radius=r-.139*M.FONT*view[2]
        stop=after+DEST*M.FONT*view[2]
        before,em=ink.position(.0,i)
        mark,rad,_,_=ink.point(.0,i)
        start=before+em*ink.cue[i][3]
        shirt=np.linalg.norm(mark-start)
        # Compare the distance of the first and last glyph from the anchor
        # on each side of the change in type mask resolution.
        advance=outline(word)[0]
        a=np.array([before[0]+advance*em,before[1]])
        b=before+[advance*em*(ink.cue[i][1]-8./532.)/advance,0.]
        last=np.linalg.norm(a-b)
        item=dict(word=word,entry_dot_displacement_px=float(shirt),entry_right_edge_roundoff_px=float(last),
                  result_origin_displacement_px=float(gap),result_dot_displacement_px=float(np.linalg.norm(bullet-stop)),
                  result_dot_radius_change_px=float(radius))
        transitions.append(item)
        print(DETAILS[i],'edge',round(last,3),'dot',round(shirt,3),'radius',round(radius,3),'delta',round(gap,3),round(np.linalg.norm(bullet-stop),3))
    save(V/'bridges.json',dict(controls=controls,transitions=transitions))
if __name__=='__main__':inspect()

