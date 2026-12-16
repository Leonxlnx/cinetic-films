"""Read the velocity edge, repeat counter and bar attacks in a 709 decode.
The tests use unannotated compressed pixels at the original 1080p resolution.
They do not infer intended values from the presence of a cursor.
"""
from pathlib import Path
import sys,argparse,json,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import poster
import repetitions as r
from clockwork import T,FPS,VEL,REPEAT,detents,display_beat,velocity,smooth,soft,mix
from paths import guard,ROOT,C,F,np,cv

def frame(b):return round(b*T*FPS)

def velocity_read(raw,f):
    b=f/(T*FPS)
    gate=r.rush_gate(b)[0]
    x,y=gate.map((r.U0+4*r.DX-32.,r.GY+2*r.DY+3.))
    # Vertical change at an unoccluded column left of the cursor.
    left=round(x)-12
    top=round(y)
    band=raw[top:round(y+68.*gate.z),left:left+24].astype('f')
    red=np.median(band[:,:,0],axis=1)
    bright=np.flatnonzero(red>=226.)
    if not len(bright):raise ValueError(f'No amber fill at {f}')
    edge=top+int(bright[0])
    measured=(1.-(edge-y)/(68.*gate.z))*127.
    planned=velocity(display_beat(b),2,4)
    desired=y+(1.-planned/127.)*68.*gate.z
    result=dict(frame=f,level=planned,estimate=round(float(measured),2),
                y=edge,expected_y=round(float(desired),2),difference=round(float(edge-desired),2))
    tile=raw[475:686,1308:1668]
    return result,tile

def counts_read(raw,f):
    dx=(r.DX-4.-16.)/8.
    at=r.STEPX-r.DX*.5+2.+8.+(dx-2.)*.5
    readings=[]
    for j in range(8):
        x,y=r.BIG.map((at+j*dx,r.STEPY+21.))
        x,y=round(x),round(y)
        value=np.median(raw[y-11:y+11,x-13:x+13,0])
        readings.append(round(float(value),1))
    count=sum(v<100. for v in readings)
    assert all(v<100. for v in readings[:count])
    assert all(v>100. for v in readings[count:])
    result=dict(frame=f,count=count,red=readings)
    tile=raw[662:789,613:1293]
    return result,tile

def action_gate(b):
    # Reconstruct the positions of the four inactive rectangles. Compare the
    # compressed bar top with this moving baseline to reject camera motion.
    normal=r.BIG.z
    travel=smooth(b,47.0625,48.36,1.81)
    z=normal*4.47**travel
    step=(r.DX-4.-16.)/8.
    first=960.-(r.DX-4.)*normal*.5+8.*normal
    center=first+(1.5*step+(step-2.)*.5)*normal
    x=mix(center,960.,travel)
    y=mix(594.+21.*normal,705.,travel)
    lock=smooth(b,48.24,49.87,1.71)
    leave=soft(b,50.39,52.)
    height=mix(12.*z,r.BAR_HEIGHT,lock)
    base=mix(y,642.-102.*leave,lock)-.5*height
    pitch=mix(step*z,r.BAR_PITCH,lock)
    return x,pitch,base,height

def attack_read(raw,f):
    x,pitch,base,height=action_gate(f/(T*FPS))
    levels=[]
    top=round(base-.29*height);end=round(base+.15*height)
    for k in range(4):
        xpos=round(x+(k-1.5)*pitch)
        band=np.median(raw[top:end,xpos-9:xpos+9,0],axis=1)
        on=np.flatnonzero(band<108.)
        if not len(on):raise ValueError(f'No stroke {k+1} at {f}')
        distance=base-(top+int(on[0]))
        levels.append(round(float(distance/height),4))
    return dict(frame=f,top=round(float(base),2),lift=levels)
def tile(raw,caption):
    out=np.full((raw.shape[0]+28,raw.shape[1],3),22,'u1')
    out[:raw.shape[0]]=raw[:,:,::-1]
    cv.putText(out,caption,(9,out.shape[0]-8),cv.FONT_HERSHEY_DUPLEX,.46,(163,193,221),1,cv.LINE_AA)
    return out

def decode(path,indices,start=0):
    for i,img in poster.selected(path,sorted(f-start for f in indices)):
        guard.budget(ROOT)
        yield i+start,np.asarray(img)

def run(movie,folder,label):
    vset=set(range(frame(VEL[0])-2,frame(41.)+6))
    cset=set(range(frame(REPEAT[0])-3,frame(REPEAT[1])+6))
    bars={b:set(range(frame(b)-3,frame(b)+13)) for b in (47.,51.)}
    aset=bars[47.]|bars[51.]
    def walk():
        if movie:yield from decode(movie,vset|cset|aset)
        else:
            yield from decode(folder/'part05.mp4',vset,1056)
            yield from decode(folder/'part06.mp4',cset|aset,1260)
    velocity_log=[];counts=[];actions=[]
    velocity_tiles=[];repeat_tiles=[]
    changes=[frame(REPEAT[0]),*[frame(b) for b in detents(REPEAT,3)]]
    for f,raw in walk():
        if f in vset:
            data,img=velocity_read(raw,f)
            velocity_log.append(data)
            if f in (frame(VEL[0]),frame(40.37),frame(40.55),frame(40.75),frame(VEL[1]),frame(41.)+1):
                velocity_tiles.append(tile(img,f'{f}    /   velocity  {data["level"]}'))
        elif f in cset:
            data,img=counts_read(raw,f)
            counts.append(data)
            if f in changes:
                repeat_tiles.append(tile(img,f'{f}    /   {data["count"]} of 8'))
        elif f in aset:actions.append(attack_read(raw,f))
    assert len(velocity_log)==len(vset) and len(counts)==len(cset)
    cv.imwrite(str(F/f'velocity-{label}.png'),np.vstack([np.hstack(velocity_tiles[i:i+2]) for i in [0,2,4]]))
    cv.imwrite(str(F/f'repeat-{label}.png'),np.vstack(repeat_tiles))
    worst=max(abs(s['difference']) for s in velocity_log)
    actual=[c['frame'] for i,c in enumerate(counts) if i and c['count']!=counts[i-1]['count']]
    attacks=[]
    for b in (47.,51.):
        portion=[a for a in actions if a['frame'] in bars[b]]
        for k in range(4):
            beat=b+.0625*k
            detected=next(a['frame'] for a in portion if a['lift'][k]>.058)
            offset=round(1000.*(detected/FPS-beat*T),2)
            attacks.append(dict(beat=beat,number=k+1,recorded=frame(beat),seen=detected,offset_ms=offset))
    result=dict(velocity=velocity_log,max_edge_error_px=worst,
                expected_detents=changes,seen_detents=actual,chips=counts,
                strokes=attacks,normalized_height=actions)
    (C/f'dynamics-{label}.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print('Velocity edge, worst error in pixels',worst,flush=True)
    print('Repeat changes, planned',changes,'observed',actual,flush=True)
    print('First visible recoil relative to sound in ms',[a['offset_ms'] for a in attacks],flush=True)
    assert worst<2.
    assert changes==actual and [q['count'] for q in counts if q['frame'] in changes]==[1,2,3,4]
    assert all(abs(q['offset_ms'])<1000./FPS for q in attacks)
    return result

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--movie',default='final.mp4')
    args.add_argument('--pieces',action='store_true',help='Use verified editor pieces before assembly')
    args.add_argument('--tag',default='final')
    opts=args.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',opts.tag):args.error('Use a short identifier')
    run(None if opts.pieces else ROOT/opts.movie,C/'master',opts.tag)

