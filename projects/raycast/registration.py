"""Reproducible, zero-based scene, contact and sound checks."""
from project import *
import json,re,hashlib

def layout():
    load=lambda name:json.loads((D/name).read_bytes())
    edits=load('edit.json')
    cues=load('cues.json')
    pts=load('details.json')
    assert edits[0]['frame']==0
    assert edits[-1]['kind']=='brand' and edits[-1]['readable']==2584
    for i,beat in enumerate(edits):
        start=beat['frame']
        end=edits[i+1]['frame']if i<len(edits)-1 else COUNT
        assert type(start) is int and start<end
        assert beat['kind'] in ('context','action','result','product','effect','copy','brand')
        assert all(beat[k].strip()for k in ('label','motion','carry'))
        for f in ('sample','readable'):
            j=beat.get(f,start)
            assert type(j) is int and start<=j<end,(start,end,f,j)
        if 'read_until' in beat:
            assert beat['readable']<beat['read_until']<=COUNT
    assert 10<=len(pts)<=15
    assert all(0<=f<COUNT and 0<=x<W and 0<=y<H for f,x,y in pts)
    assert cues==sorted(cues,key=lambda v:v['frame'])
    assert all(type(v['frame'])is int and 0<=v['frame']<COUNT and v['action']for v in cues)
    from score import score
    takes=score()
    assert [t.cue()for t in takes if t.witness]==cues
    return {'beats':len(edits),'details':len(pts),'cues':len(cues),'placements':len(takes),
            'last_still':COUNT-edits[-1]['readable']}

def return_gap():
    # The ball crosses just to the left of the N near the bottom of the
    # square. Use the actual ink width of the line, not a crop estimate.
    # This conservative box also includes all space between letterforms.
    import relay,math
    from typeplay import word,layout
    page=relay.SQUARE
    slot=relay.STAGE[page]
    scale=slot.w/page.width
    size=page.info_size
    park=word('North Park',size,525,-.025)
    hour=word('10 am',size,525,-.025)
    x1,x2,base=layout(page.width/2,page.height*page.info,size,park,hour)
    left=slot.x+scale*(x1-park.w)
    right=slot.x+scale*(x2+hour.w)
    top=slot.y+scale*(base+min(park.y0,hour.y0))
    bottom=slot.y+scale*(base+max(park.y1,hour.y1))
    def distance(t):
        x,y,r,_=relay.track(t)
        dx=max(0,left-x,x-right)
        dy=max(0,top-y,y-bottom)
        return math.hypot(dx,dy)-r
    v,t=min((distance(n/16),n/16)for n in range(1522*16,1554*16+1))
    return {'px':round(v,5),'at':t}

def geometry():
    import measure,runway,mark_control
    from layout_review import record
    from hurdle_type import probe,baseline_lag,slogan,step_down
    data=measure.solve()
    fail=max(row.get('max_px',row.get('px',0))for row in data['joins'].values())
    assert fail<.001,fail
    assert max(q['maximum_gap']for q in data['nose'])<.001
    assert min(min(q['approach'][1],q['leave'][1])for q in data['nose'])>0
    assert data['type']['word_gap'][0]>70
    assert data['type']['handle_gap'][0]>23
    (D/'proof/geometry.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n','utf8')
    results={'joins':len(data['joins']),'maximum_registration_error':fail,
             'support_intervals':len(data['nose']),'word_clearance':data['type']['word_gap']}
    runway.feet()
    early=[]
    for a,b in [(90,232),(232,651),(651,739),(798,871),(916,981)]:
        previous={}
        max_shift=0
        reach=0
        plants=0
        for n in range(2*a,2*b):
            planted={}
            for key,(x,y,e,roll)in runway.contacts(n*.5).items():
                reach=max(e,reach)
                if y<-.001:continue
                if key not in previous:plants+=1
                planted[key]=previous.get(key,x)
                max_shift=max(max_shift,abs(planted[key]-x))
            previous=planted
        early.append(dict(start=a,stop=b,longest_slip=round(max_shift,6),
                          extension=round(reach,5),planted_intervals=plants))
    results['paws']=early
    assert all(v['extension']<=1.0001 and v['longest_slip']<.01 for v in early)
    check()
    shaped=[(n/4,record(n/4))for n in range(915*4,976*4)]
    space={key:min((round(row[key],3),f)for f,row in shaped)for key in shaped[0][1]}
    results['title_exchange']=space
    assert all(q[0]>1 for q in space.values()),space
    assert space['eye and fetch'][0]>30 and space['words'][0]>14
    period=min(probe(f/4)['bead']for f in range(1176*4,1196*4))
    results['period_clearance']=period
    assert period[0]>6
    results['name_clearance']=return_gap()
    assert results['name_clearance']['px']>12
    q=slogan()
    letters=q.glyphs
    def down(f,g):return step_down(f,baseline_lag(g,q))
    results['largest_baseline_offset']=round(max(abs(down(f,a)-down(f,b))
        for f in range(1222,1271)for a,b in zip(letters,letters[1:])),4)
    gaps=[min((round(mark_control.gap(n/8,i),5),n/8)for n in range(2487*8,2498*8))for i in range(3)]
    results['rebound_gaps']=gaps
    assert min(gaps[0][0],gaps[2][0])>5 and abs(gaps[1][0])<.001
    import stripe_study
    seam=stripe_study.register()
    assert max(abs(j) for row in seam for j in row)<.0001
    results['cobalt_joint']=seam
    import pull_study
    results['poppy']=pull_study.inspect_zip()
    pull=results['print_tug']=pull_study.measure(0)
    assert pull['minimum']>=17.99 and pull['max_speed']<23,pull
    import flag
    results['tip_error']=round(flag.test(),6)
    assert results['tip_error']<.01
    return results

def write():
    data=layout()
    data.update(geometry())
    data['checked']=utc()
    out=D/'proof/registration.json'
    out.write_text(json.dumps(data,indent=2)+'\n','utf8')
    print(utc(),'geometry',data['joins'],'joins and',data['support_intervals'],'contact sequences passed.',flush=True)
    return data

if __name__=='__main__':
    if '--labels' in sys.argv:print(layout())
    else:write()
