"""Verify the actual animated print throughout the transitions between poses.

Read the rounded cubic controls from each delivered SVG. The local orientation
of a curved face and the adjacent clear gap is the sign of a bivariate
Bernstein polynomial at each boundary. Both signs extend across the face
because the map uses straight rulings. Integer coefficients and exact midpoint
subdivision avoid relying on a sparse set of animation frames.
"""
from pathlib import Path
from math import comb,hypot
from fractions import Fraction
import re,sys,json
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
SVG='{http://www.w3.org/2000/svg}'
BASE=20*10**6

def controls(path):
    nums=re.findall(r'-?[0-9]+\.[0-9]{3}',path)
    assert len(nums)==16
    q=tuple(int(x.replace('.','')) for x in nums)
    pts=tuple(zip(q[::2],q[1::2]))
    return pts[:4],pts[7:3:-1]

def difference(a,b):
    return a[0]-b[0],a[1]-b[1]
def determinant(a,b):
    return a[0]*b[1]-a[1]*b[0]
def jacobian(left,right,side,at):
    # The across-strip derivative has degree 3 in the path parameter
    # and degree 1 in opening. The along-strip derivative has degree 2
    # and degree 1. Their determinant has degree 5 by 2.
    table=[[0]*6 for i in range(3)]
    edge=(left,right)[at]
    for phase in (0,1):
        for other in (0,1):
            step=phase+other
            for i in range(4):
                width=difference(right[phase][i],left[phase][i])
                for j in range(3):
                    tangent=difference(edge[other][j+1],edge[other][j])
                    weight=comb(3,i)*comb(2,j)*20//(comb(2,step)*comb(5,i+j))
                    table[step][i+j]+=3*weight*side*determinant(width,tangent)
    return table

def split(line):
    a=list(line)
    left=[];right=[];n=len(line)-1
    for level in range(n+1):
        left.append(a[0]<<(n-level));right.append(a[-1]<<(n-level))
        a=[x+y for x,y in zip(a,a[1:])]
    return left,right[::-1]

def lower(data,den=BASE,depth=0):
    m=min(map(min,data))
    if m>0:return Fraction(m,den),depth
    if depth>=14:raise ValueError(('Could not prove positive local area',data))
    halves=[split(row) for row in data]
    groups=[list(zip(*(p[j] for p in halves))) for j in range(2)]
    values=[lower(group,den<<(len(data[0])-1),depth+1) for group in groups]
    return min(d for d,_ in values),max(h for _,h in values)

def transfer(element):
    moves=element.findall(SVG+'animate')
    assert all(m.get('keyTimes')=='0;.19;.5;.71;1' and m.get('dur')=='8s' for m in moves)
    curves={n.get('attributeName'):n.get('values').split(';') for n in moves}
    assert all(len(q)==5 and q[0]==q[1]==q[4] and q[2]==q[3] for q in curves.values())
    return curves

def check(file):
    root=ET.parse(file).getroot()
    gradients={e.get('id'):transfer(e) for e in root.findall(SVG+'linearGradient')}
    rows={-1:[],1:[]}
    limits=[1920*1000,1080*1000,1920*1000,1080*1000]
    colors=[]
    for path in root.findall(SVG+'path'):
        control=transfer(path)['d']
        initial=controls(control[0]);opened=controls(control[2])
        tag=path.get('fill')[5:-1]
        sign,index,returning=map(int,tag[1:].split('_'))
        assert sign in (-1,1) and 2*index+returning==len(rows[sign])
        g=gradients[tag]
        vectors=[]
        for i,(l,r) in enumerate((initial,opened)):
            k=i*2
            c=tuple(int(g[key][k].replace('.','')) for key in ('x1','y1','x2','y2'))
            assert c==l[0]+r[-1]
            vectors.append(difference(l[0],r[-1]))
            for x,y in l+r:
                limits=[min(a,b) for a,b in zip(limits,[x,y,1920000-x,1080000-y])]
        d=difference(vectors[1],vectors[0])
        dd=d[0]**2+d[1]**2
        k=max(0.,min(1.,-sum(a*b for a,b in zip(vectors[0],d))/max(1,dd)))
        colors.append(hypot(*(v+y*k for v,y in zip(vectors[0],d)))/1000.)
        rows[sign].append(tuple(zip(initial,opened)))
    report=[]
    for side,parts in rows.items():
        last=None
        records=[]
        for i,(start,end) in enumerate(parts):
            if last:
                if i%2:assert last==start
                else:records.append((i,'gap',last,start))
            records.append((i,'return' if i%2 else 'face',start,end))
            last=end
        for index,kind,left,right in records:
            tests=[lower(jacobian(left,right,side,n)) for n in (0,1)]
            area=min(v for v,_ in tests)
            depth=max(d for _,d in tests)
            report.append(dict(side=side,face=index,kind=kind,area_bound=round(float(area),5),divisions=depth))
    assert min(limits)>0 and min(colors)>1.
    result=dict(name=file.name,regions=len(report),minimum_area_bound=min(r['area_bound'] for r in report),
         smallest_gradient_vector=round(min(colors),3),control_hull_margins_ltrb=[v/1000 for v in limits],
         deepest_bisection=max(r['divisions'] for r in report))
    print(result,flush=True)
    return dict(**result,checks=report)

def run(folder):
    folder.mkdir(exist_ok=True,parents=True)
    data=[]
    for key in ('before','between','after'):
        budget(ROOT)
        data.append(check(ROOT/'extras'/(key+'.svg')))
    result=dict(description='Positive local area determinants for each SVG face and gap at all interpolation phases. The bounds are in square native pixels per unit change in local coordinates.',
                variants=data)
    (folder/'orientation.json').write_text(json.dumps(result,indent=2),'utf8')
    return result
if __name__=='__main__':run(ROOT/'research/preflight/program')
