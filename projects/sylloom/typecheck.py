"""Cross-check the advertising language, type sizes and optical reserves.

This script reads vector measurements, never frame thumbnails. It checks
intended colors in stable poses. The exposure and the compressed edge
reads are reviewed separately in the actual soundtrack edit.
"""
from sentence import *
from signature import badge
from opening import home,first
from sustain import structure
import ast,json

# Frame, support, main ink, accent within the readable pose.
INKS={
    0:(INK,SNOW,LILAC),
    109:(PAPER,INK,PURPLE),
    349:(LILAC,INK,LILAC_INK),
    540:('faf8f6',INK,'995208'),
    805:(INK,SNOW,YOLK),
    1040:(YOLK,INK,PURPLE),
    1141:('faf8f6',INK,'995208'),
    1254:('faf8f6',INK,PURPLE),
    1493:('faf8f6',INK,PURPLE),
    1592:('faf8f6',INK,PURPLE),
    1941:(LILAC,INK,LILAC_INK),
    2061:(LILAC,INK,LILAC_INK),
    2544:(INK,SNOW,LILAC),
}

def luminance(c):
    p=[v/255. for v in rgb(c)]
    return sum(a*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4)for a,v in zip([.2126,.7152,.0722],p))

def contrast(a,b):
    v=luminance(a);w=luminance(b)
    return (max(v,w)+.05)/(min(v,w)+.05)

def lines():
    layouts={}
    for file in ('opening','firstline','link','exchange','stress','sustain','rewrite','readout'):
        source=ast.parse((P/(file+'.py')).read_text('utf-8-sig'))
        for node in ast.walk(source):
            if isinstance(node,ast.Call)and isinstance(node.func,ast.Name)and node.func.id=='phrase':
                text,size,weight,tracking=[ast.literal_eval(k) for k in node.args]
                if text in layouts:
                    assert layouts[text]==(size,weight,tracking),text
                layouts[text]=(size,weight,tracking)
    return layouts

def union(paths):
    outline=sk.Path()
    for path in paths:outline.addPath(path)
    return outline.computeTightBounds()

def delivery(line,index,layouts):
    extra=0.
    if index==0:
        logo,ph,l,r=first()
        assert 'Sylloom '+ph.L.text==line
        x=home(90)
        offset=x[-1];size=x[1]
        rect=union([*logo,tx(ph.L.full,offset,-ph.cy)])
        return size,rect.width()*size/131,rect.height()*size/131
    if index==2544:
        assert line=='Sylloom'
        rect=union(badge())
        return 146,rect.width()*146/131,rect.height()*146/131
    size,weight,tracking=layouts[line]
    body=shape(line,size,weight,tracking)
    if index==1040:extra=36.
    if index==1254:extra=structure()[0].computeTightBounds().width()
    return size,body.w+extra,body.b.height()

def instruments():
    from song import bar
    performances=[]
    for start,first,last in ((48,'Play','again'),(60,'Say','again'),(64,'Say','louder'),(80,'Play','louder')):
        actor=bar(first,last)
        slots=phrase_frames(start)
        entry=dict(text=actor.text,start_beat=start,start_frame=f(start),timings=[])
        for part,event in zip(actor.pieces,('clap','kick','pickup','hold')):
            frame=getattr(slots,event)
            item=dict(part=part.word,event=event,frame=frame,offset=frame-f(start))
            if event=='hold':
                item.update(two_beat_end=slots.end,duration_frames=slots.end-frame)
            if start==80:
                item.update(silent_replay=frame-(f(80)-f(76)))
            entry['timings'].append(item)
        performances.append(entry)
    return performances

def audit():
    plan=json.loads((P/'edit.json').read_text('utf-8-sig'))
    lookup=lines()
    missing=set(INKS)
    source=[]
    for beat in plan:
        if 'line'not in beat:continue
        text=beat['line']
        i=beat['frame']
        missing.remove(i)
        bg,v,a=INKS[i]
        n,w,h=delivery(text,i,lookup)
        read=beat['read_until']-beat['readable']
        margin=.5*(1920-w)
        ratios=[round(contrast(bg,col),2)for col in (v,a)]
        source.append(dict(frame=i,line=text,read_frames=read,
            type_px=n,widest_pose_px=round(w,2),minimum_settled_margin_px=round(margin,2),
            ink_height_px=round(h,2),at_384_px=round(h/5,2),contrast=ratios))
        assert 88<=n<=155 and margin>100 and min(ratios)>=4.
    assert not missing
    report=dict(method='HarfBuzz outline positions and the two expanded word widths. '
        'Stable main and accent colors in sRGB. Highlights crossing the faces briefly are excluded.',
        frames=sum(v['read_frames'] for v in source),
        narrowest_margin=min(v['minimum_settled_margin_px'] for v in source),
        smallest_ink_height_at_384=min(v['at_384_px'] for v in source),
        lowest_accent=min(v['contrast'][1] for v in source),
        passages=source,performance_slots=instruments())
    (P/'proof'/'type-measurements.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n','utf-8')
    print({k:v for k,v in report.items()if k not in ('passages','method','performance_slots')})
    return report

if __name__=='__main__':audit()
