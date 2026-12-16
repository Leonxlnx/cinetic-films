"""Independent raster checks for the visible interaction and resulting ball motion."""
from pathlib import Path
import sys, csv, json
from argparse import ArgumentParser
from contextlib import ExitStack
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from common import *
from board import frames
import prototype as p

def state_camera(b):
    # Evaluate the shot camera without drawing any UI. Label contents,
    # expected menu actions and ball trajectory come from the interaction spec.
    g=SimpleNamespace(center=b,c=None,fg=None,rack=0.)
    data={}
    def tip(g,cam,b,clicks,pos,u=1.,held=None):
        data['cursor']=cam.at(*pos)
        data['scale']=u*.99*cam.z
    def preview_tip(c,x,y,u,b,*args,**kwargs):
        data['cursor']=(x,y)
        data['scale']=u
    def line(c,cam,b,x,y,connected):data['endpoint']=cam.at(x,y)
    def noop(*args,**kwargs):pass
    with ExitStack() as stack:
        for name in ('canvas','interaction','panel','toolbar','rail'):
            stack.enter_context(patch.object(p,name,noop))
        stack.enter_context(patch.object(p,'pulse_click',tip))
        stack.enter_context(patch.object(p,'connection',line))
        if b>=38.23:
            stack.enter_context(patch.object(p,'poster',noop))
            stack.enter_context(patch.object(p,'cursor',preview_tip))
            p.preview(g,b)
        else:
            data['cam']=(p.to_prototype if b<12.45 else p.wire if b<23.98 else p.detail)(g,b)
    return data

def field_rows(b,cam):
    # Text shapes visible in each UI state. The geometry is expressed
    # in the inspector's own pixels, independent of the actual draw commands.
    x0,y0=cam.at(3478,-110)
    z=4.34*cam.z
    def value(key,text,x,y,sz=11.28,ls=-.006,white=False):
        return key,text,x0+z*x,y0+z*y,sz*z,ls,white
    yield value('trigger','On click',99,62.95)
    yield value('action','Navigate to',99,94.95)
    yield value('destination','Ace',99,126.95)
    if b<27.:
        yield value('initial','Instant',99,173.95)
    elif b<30.:
        pop=.984+.016*arrival(b,26.98,27.28)
        yield value('choice','Smart animate',85.+25.*pop,158.+65.7*pop,11.5*pop,-.003,True)
    else:
        yield value('animation','Smart animate',99,173.95)
        yield value('curve','Ease out',99,205.95)
        duration='300ms' if b<33.14 else '9' if b<33.43 else '90' if b<33.64 else '900' if b<34.24 else '900ms'
        yield value('duration',duration,118,238.,11.3)

def inspect_field(img,item):
    key,text,x,y,size,ls,white=item
    k=img.shape[1]/1920.
    x*=k;y*=k;size*=k
    path,advance,em=shape(text,'Text',ls)
    bounds=path.computeTightBounds()
    top=y+size*(.349+bounds.top()/em)
    ink_h=bounds.height()*size/em
    left=x+bounds.left()*size/em
    ink_w=bounds.width()*size/em
    guard_px=max(2,round(size*.095))
    x0=floor(left)-guard_px;y0=floor(top)-guard_px
    x1=ceil(left+ink_w)+guard_px;y1=ceil(top+ink_h)+guard_px
    if x0<0 or y0<0 or x1>img.shape[1] or y1>img.shape[0]:return
    patch_px=img[y0:y1,x0:x1]
    h,w=patch_px.shape[:2]
    buf=np.zeros((h,w,4),np.uint8)
    info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,buf,w*4)
    c=surface.getCanvas()
    txt(c,text,x-x0,y-y0,size,W,'Text',ls,0.)
    if key=='duration' and text.isdigit():
        # While entering the number, a one-unit insertion caret occupies
        # the right edge of the patch. Compare it along with the digits.
        bar=x-x0+advance*size
        h=7.*size/11.3
        line(c,bar,y-y0-h,bar,y-y0+h,.94*size/11.3,W)
    alpha=buf[:,:,3]
    target=cv.transform(patch_px,np.array([[.2126,.7152,.0722]],np.float32))
    if not white:target=255-target
    corr=cv.matchTemplate(target,alpha,cv.TM_CCOEFF_NORMED)[0,0]
    fg,bg=target[alpha>=168],target[alpha<=28]
    if not len(fg) or not len(bg):return
    return {'field':key,'value':text,'visible_height':round(ink_h,2),
            'correlation':round(float(corr),4),'ink_delta':round(float(np.median(fg))-float(np.median(bg)),1),
            'x':int(round(left)),'y':int(round(top))}

def wire(img,camera):
    cam=camera['cam']
    x0,y0=cam.at(1828.,477.)
    x3,y3=camera['endpoint']
    scale=img.shape[1]/1920.
    if x3-x0<48:return
    dx=max(5.,(x3-x0)*.47)
    a=np.linspace(.04,.96,100)
    z=1.-a
    x=x0*z**3+3.*(x0+dx)*z*z*a+3.*(x3-dx)*z*a*a+x3*a**3
    y=y0*z**3+3.*y0*z*z*a+3.*y3*z*a*a+y3*a**3
    left,_=cam.at(1932.,0)
    right,_=cam.at(2718.,0)
    keep=(x>max(12,left))&(x<min(1908,right))&(y>12)&(y<1068)
    if np.count_nonzero(keep)<12:return
    xx=np.floor(x[keep]*scale).astype(int)
    yy=np.floor(y[keep]*scale).astype(int)
    result=[]
    for j in range(-1,2):
        rgb=img[yy+j,xx].astype(np.int32)
        r,g,b=rgb.T
        result.append((b-r>68)&(b-g>27)&(g>75)&(b>188))
    return {'samples':len(xx),'blue_support':round(float(np.mean(np.any(result,axis=0))),4)}

def target_distance(action,shot):
    """Signed tip distance inside the intended control, in 1080p pixels."""
    px,py=shot['cursor']
    if action=='Trigger hotspot':
        return 352.-hypot(px-1476.,py-477.)
    camera=shot['cam']
    def rect_distance(x,y,w,h):
        return min(px-x,x+w-px,py-y,y+h-py)
    if action in ('Select ball','Drag starts'):
        x,y=camera.at(1476. if action=='Select ball' else 1828.,477.)
        radius=352. if action=='Select ball' else 9.*3.64
        return radius*camera.z-hypot(px-x,py-y)
    if action=='Release destination':
        x,y=camera.at(2730.,382.)
        return rect_distance(x,y,1920.*camera.z,1080.*camera.z)
    if action in ('Prototype tab','Present'):
        x,y=camera.at(2172. if action=='Prototype tab' else 4728.,-330.)
        y=min(y,0.);u=4.45*camera.z
        if action=='Prototype tab':return rect_distance(x+65.*u,y+48.*u,71.*u,24.*u)
        return rect_distance(x+126.*u,y+8.*u,32.*u,32.*u)
    x,y=camera.at(3478.,-110.)
    u=4.34*camera.z
    bounds={'Open animation picker':(91.,162.,147.,24.),
            'Smart animate':(90.,212.,150.,24.),
            'Select duration':(91.,226.,147.,24.)}
    left,top,w,h=bounds[action]
    return rect_distance(x+left*u,y+top*u,w*u,h*u)

def press_check(img,f,b,cam,act):
    px,py=cam['cursor']
    z=cam['scale']*(1.-.18*pulse(b,act['hitBeat'],.095 if b<act['hitBeat'] else .19))
    alpha=radians(-12.)
    x=px+z*(12.*cos(alpha)-23.*sin(alpha))
    y=py+z*(12.*sin(alpha)+23.*cos(alpha))
    sc=img.shape[1]/1920.
    outer=max(1,int(round(3*z*sc)))
    cx=round(x*sc);cy=round(y*sc)
    px_ink=img[cy-outer:cy+outer+1,cx-outer:cx+outer+1]
    med=float(np.median(px_ink)) if px_ink.size else None
    return {'frame':f,'action':act['action'],'tip_xy':[round(px,1),round(py,1)],
            'target_margin_px':round(target_distance(act['action'],cam),2),
            'interior_level':round(med,2) if med is not None else None,
            'nominal_sound_to_frame_ms':round(1000.*(f/FPS-act['hitBeat']*B),3)}

def track(img,f):
    sc=img.shape[1]/1920.
    # Yellow felt excludes chalk, blue fields, orange clay and the pointer.
    m=cv.inRange(img,(119,140,0),(255,255,183))
    m[cv.subtract(img[:,:,1],img[:,:,2])<61]=0
    points=cv.findNonZero(m)
    if points is None or len(points)<900:raise ValueError(f'No ball at frame {f}.')
    contour=cv.convexHull(points)
    if len(contour)<8:raise ValueError(f'No round outline at {f}.')
    (x,y),(w,h),ang=cv.fitEllipse(contour)
    x=(x+.5)/sc;y=(y+.5)/sc;r=(w+h)*.25/sc
    # The published easing shorthand is cubic-bezier(0,0,.58,1).
    # Invert x by interpolation, without calling the renderer's timing helper.
    u=np.linspace(0.,1.,2001)
    t=min(1.,max(0.,(f/FPS-42.*B)/.9))
    val=float(np.interp(t,3*.58*u*u*(1.-u)+u**3,3*u*u*(1.-u)+u**3))
    px=1476.+(384.-1476.)*val;py=477.+(602.-477.)*val
    rad=352.+(297.-352.)*val
    return {'frame':f,'x':round(x,3),'y':round(y,3),'r':round(r,3),
            'target_x':round(px,3),'target_y':round(py,3),'target_r':round(rad,3),
            'error_px':round(float(hypot(x-px,y-py)),3),'linear_x_error':round(abs(1476.-1092.*t-x),3)}

def table(path,rows):
    if not rows:return
    with path.open('w',newline='',encoding='utf-8') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def duration_fit(samples):
    # Infer the start and duration independently from the measured x motion.
    # Use the stable silhouettes to remove a constant edge-lighting bias.
    first=[r['x'] for r in samples if r['frame']<=1181]
    last=[r['x'] for r in samples if r['frame']>=1236]
    if min(len(first),len(last))<2:return None
    src,dst=map(np.median,(first,last))
    progress=(np.array([r['x'] for r in samples])-src)/(dst-src)
    interior=(progress>.04)&(progress<.96)
    u=np.linspace(0.,1.,2001)
    tc=np.interp(progress[interior],3*u*u*(1-u)+u**3,3*.58*u*u*(1-u)+u**3)
    clock=np.array([r['frame']/60.*1000. for r in samples])[interior]
    coef=np.column_stack((np.ones(len(tc)),tc))
    start,duration=np.linalg.lstsq(coef,clock,rcond=None)[0]
    return {'samples':len(tc),'start_ms':round(float(start),3),'duration_ms':round(float(duration),3),
            'duration_frames':round(float(duration*.06),3),'start_minus_click_ms':round(float(start-42*B*1000),3),
            'method':'Inverse ease-out timing from the central 4 to 96 percent of the measured ball travel.'}

def summarize(rows):
    result={}
    for key in dict.fromkeys((m['field'],m['value']) for m in rows):
        labels=[r for r in rows if (r['field'],r['value'])==key]
        scores=[m['correlation'] for m in labels]
        low=min(labels,key=lambda v:v['correlation'])
        result['-'.join(key)]={'frames':[labels[0]['frame'],labels[-1]['frame']],'samples':len(labels),
            'median_correlation':round(float(np.median(scores)),4),'min_correlation':min(scores),
            'lowest_frame':low['frame'],'median_ink_delta':float(np.median([r['ink_delta'] for r in labels])),
            'max_height':max(r['visible_height'] for r in labels)}
    return result

def analyze(video,out,start=0,last=1266,width=960):
    out.mkdir(exist_ok=True,parents=True)
    records=json.loads((ROOT/'cues.json').read_text(encoding='utf-8'))
    names=['Select ball','Prototype tab','Drag starts','Release destination','Open animation picker',
           'Smart animate','Select duration','Present','Trigger hotspot']
    hits={max(r['frame'],113):r for r in records if r['action'] in names}
    fields=[];phone=[];traces=[];wires=[];clicks=[]
    picks=[678,702,730,756,768,795,810,837,844,864,918,934,942,952,966,986]
    ids=sorted(set([*hits,*picks,759,760,843,844,*range(426,628,3),*range(675,1013,2),*range(916,970),*range(1176,1241)]))
    moments=[]
    requests=[i-start for i in ids if start<=i<last]
    for local,img in frames(video,requests,width):
        i=start+local
        b=i/(B*FPS)
        if i>=1176:
            if i in hits:clicks.append(press_check(img,i,b,state_camera(b),hits[i]))
            traces.append(track(img,i));continue
        pos=state_camera(b)
        if i in hits:clicks.append(press_check(img,i,b,pos,hits[i]))
        if 426<=i<628:
            reading=wire(img,pos)
            if reading:wires.append({'frame':i,**reading})
        if 675<=i<=1012:
            small=cv.resize(img,(384,216),interpolation=cv.INTER_AREA)
            for spec in field_rows(b,pos['cam']):
                for samples,image in [(fields,img),(phone,small)]:
                    result=inspect_field(image,spec)
                    if result:samples.append({'frame':i,**result})
            if i in picks:moments.append(small)
    table(out/'fields.csv',fields)
    table(out/'mobile.csv',phone)
    table(out/'ball.csv',traces)
    table(out/'wire.csv',wires)
    if len(moments)>=4:
        k=len(moments)//4*4
        gap=4;w=384;h=216
        grid=np.full(((h+gap)*(k//4)-gap,(w+gap)*4-gap,3),31,np.uint8)
        for i,m in enumerate(moments[:k]):
            x=i%4*(w+gap);y=i//4*(h+gap)
            grid[y:y+h,x:x+w]=m
        cv.imwrite(str(out/'mobile-fields.png'),grid[:,:,::-1])
    summary={'video':video.name,'sampled_width':width,'measured_ui':summarize(fields),
             'at_width_384':summarize(phone),'pointer':clicks,
             'method':'Expected glyphs and editing carets compared with decoded luminance. Correlation measures local shape agreement. Reading time needs a separate visual check.'}
    if wires:
        summary['connection']={'samples':len(wires),'median_support':float(np.median([m['blue_support'] for m in wires])),
                               'minimum':min(wires,key=lambda m:m['blue_support'])}
    keys=[m for m in records if m['action']=='Duration key']
    observed={}
    for label,hit in zip(('9','90','900','900ms'),keys):
        valid=[r for r in fields if r['field']=='duration' and r['value']==label and r['correlation']>.9]
        if valid:
            i=valid[0]['frame']
            observed[label]={'first_expected_frame_with_shape_match':i,'cue_frame':hit['frame'],
                             'nominal_sound_to_frame_ms':round(1000.*(i/60.-hit['hitBeat']*B),3)}
    if observed:summary['keystrokes']=observed
    if traces:
        summary['ball']={'samples':len(traces),'nominal_duration_ms':900,'nominal_transition_frames':54,
                        'measured':duration_fit(traces),
                        'median_position_error':float(np.median([m['error_px'] for m in traces])),
                        'peak_position_error':max(traces,key=lambda m:m['error_px']),
                        'linear_median_x_error':float(np.median([m['linear_x_error'] for m in traces])),
                        'input_mix':'Independent fit to the yellow silhouette, compared to the Ease out curve at 60 fps.'}
    (out/'interaction.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print({k:v for k,v in summary.items() if k not in ('measured_ui','at_width_384')},flush=True)
    for k,v in summary['measured_ui'].items():print(k,v['frames'],v['median_correlation'],v['min_correlation'],v['lowest_frame'],flush=True)
    return summary

if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('video',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--start',type=int,default=0);a.add_argument('--last',type=int,default=1266)
    a.add_argument('--width',type=int,default=960)
    args=a.parse_args()
    analyze(args.video,args.out,args.start,args.last,args.width)
