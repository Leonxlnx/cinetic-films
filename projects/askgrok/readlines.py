"""Static geometry checks for the edited conversation, independent of raster frames.

Negative space matters most when several pieces move in different directions.
These tests operate only on measured outline bounds and location functions.
"""
from close import *

def join_bounds(*boxes):
    b=np.asarray(boxes,dtype='float64')
    return float(b[:,0].min()),float(b[:,1].min()),float(b[:,2].max()),float(b[:,3].max())

def clearance(upper,lower):
    """Minimum separating-axis gap. Negative values mean the boxes overlap."""
    x,y,r,d=upper
    u,v,s,t=lower
    return max(y-t,v-d,x-s,u-r)

def inside(bounds,minimum=0.):
    x,y,r,d=bounds
    return min(x,y,1920.-r,1080.-d)-minimum

def score(values):
    value,at=min(values)
    return ('%.1f'%value)+' at '+('%.2f'%at).rstrip('0').rstrip('.')

def items_label(item):
    return join_bounds(*(part.ink for part in compact_parts(item)))

def continuity():
    a=title_loc(83.,0).box(GREET.ink)[0]
    b=intro_loc(84.,0).box(INTRO.ink)[0]
    assert abs(a-b)<.0001
    print('Opening join',round(a,2),'px')
    for i,entry in enumerate(HISTORY):
        run=compact_parts(entry)[2]
        t=ENTRY[i]
        x,y=rail(t,i).map(*run.anchor())
        assert abs(y-540.)<8.
        assert abs(x-960.)<140.
        assert focus_value(t,i)==1.
        assert rail(405.,i).map()==ring_entries(405.,i).map()
        print('Reply',i+1,entry.body,round(x,2),round(y,2),
              'focus',round(focus_value(t,i),3))
    # The emitter and recipient agree when fragment drawing becomes a complete line.
    for i in range(3):
        settled=title_loc(57.,i)
        assert np.allclose((settled.x,settled.y,settled.k,settled.opacity),(0.,0.,1.,1.))
    for i in range(5):assert intro_loc(160.,i)==Motion(0.,0.)

def independent_lines():
    header=[]
    rule=[]
    rows=[]
    edges=[]
    footnote=[]
    pulse=[]
    for t in np.arange(37.,405.01,.25):
        loc=[rail(t,i) for i in range(4)]
        b=[a.box(items_label(item)) for item,a in zip(HISTORY,loc)]
        head=header_pos(t)
        line=rule_pos(t)
        if head.opacity>.05:
            header.append((b[0][1]-head.map(0.,89.)[1],t))
        if line.opacity>.05:
            top=line.map(0.,-9.)[1]
            bottom=line.map(0.,13.)[1]
            rule.append((min(top-b[0][3],b[1][1]-bottom),t))
        for i in range(3):
            if min(loc[i].opacity,loc[i+1].opacity)>.08:
                rows.append((b[i+1][1]-b[i][3],t))
        if t>=241.:
            edges.append((inside(join_bounds(*b)),t))
        if 84.<=t<=218.:
            title=intro_loc(t,0)
            present=title.box(INTRO.ink)
            if title.opacity>.04:
                pulse.append((clearance(b[0],present),t))
                if line.opacity>.1:
                    footnote.append((line.map(0.,-9.)[1]-present[3],t))
    for label,values,minimum in [
        ('Header to parent',header,68.),('Reply rule to text',rule,26.),
        ('Compact row separation',rows,36.),('Outer frame clearance',edges,27.),
        ('Parent to editorial line',pulse,26.),('Editorial line to rule',footnote,28.)]:
        print(label,score(values))
        assert min(values)[0]>=minimum,(label,min(values))

def first():
    continuity()
    independent_lines()

if __name__=='__main__':
    guard.budget(P,10)
    for name in sys.argv[1:]:globals()[name]()
