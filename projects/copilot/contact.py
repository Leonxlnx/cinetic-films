"""Trace authoring events through the editor, keyboard, palette and turning leaves.

This is distinct from waveform-based timing. Visual state and the schedule
are always available. A delay is reported only at the confidence supported
by the decoded stereo recording.
"""
from film import *

class Trace:
    def __init__(self):
        self.items=[]
        self.press=self
        self.res=1.
        self.turn=None
        self.force=0.
    def make(self,name,*arg,**kw):
        self.items.append(name)
        return name
    def ui(self,name,*arg,**kw):
        self.items.append(name)
        return name
    def key(self,x,y,z,angle,pressure,opacity,hue,cam):
        self.force=pressure*opacity
    def draw(self,*args,**kw):
        if 'turnPages' in kw:self.turn=kw['turnPages']
    def glyph(self,word):return word
    def open(self,*args,**kw):pass
    def full(self,*args,**kw):pass

def state(k):
    st=Trace()
    if 363<=k<439:entry.first_edit(st,float(k))
    elif 771<=k<=hint.JUMP:hint.hint(st,float(k))
    elif hint.JUMP<k<1034:hint.hint_key(st,float(k),hint.hint_camera(hint.JUMP))
    elif traverse.LAND<=k<1572:register.ink_motion(st,float(k))
    elif 2186<=k<2365:signet.signature(st,float(k))
    return st

def contacts():
    groups=[(363,439),(771,1034),(1318,1572),(2186,2365)]
    trace={k:state(k) for a,b in groups for k in range(a,b)}
    def begins(name):
        return min(k for k,st in trace.items() if name in st.items)
    actions=[]
    def expose(action,visual,event,offset=0.,occurrence=0):
        actions.append(dict(action=action,visible=visual,frame=event,offset=offset,occurrence=occurrence))
    expose('Select six','Selection appears',begins('e-select'))
    expose('Enter one','First digit',begins('e-first'))
    expose('Enter two','Second digit',begins('e-new'))
    expose('Go To or Accept','Command highlight',begins('tooltip1'))
    for occurrence,(a,b) in enumerate([(988,1026),(1521,1566)]):
        frames=[k for k in range(a,b) if trace[k].force>.999]
        if not frames:raise ValueError((a,b,'missing pressure'))
        expose('Keycap contact','First frame at full travel',frames[0],occurrence=occurrence)
        name='Jump begins' if not occurrence else 'Accepted text appears'
        k=hint.JUMP+1 if not occurrence else begins('accept')
        expose('Tab contact',name,k,offset=1.,occurrence=occurrence)
    for row in (10,11,12,13,17,18,19,20):
        center=min(range(1018,1319),key=lambda q:abs(traverse.focus_row(q)-row))
        expose('Turn the color at line '+str(row),'Palette row at axis',center)
    center=range(2187,2365)
    for j in range(12):
        def error(q):
            a,b,_,_=trace[q].turn
            return abs(a-j*b-.5)
        k=min(center,key=error)
        expose('Turn over fold '+str(j+1),'Printed front is edge on',k)
    return actions

def verify(folder,tag=''):
    cues=json.loads((ROOT/(tag+'-cues.json' if tag else 'cues.json')).read_text('utf8'))
    values=folder/'source-matches.json'
    measured=json.loads(values.read_text('utf8')) if values.exists() else None
    if measured is not None:
        assert len(measured)==len(cues)
        assert all((n['frame'],n['action'])==(a['frame'],a['action']) for n,a in zip(cues,measured))
    rows=[]
    for action in contacts():
        number=[i for i,q in enumerate(cues) if q['action']==action['action']][action['occurrence']]
        q=cues[number]
        sample=q['start_sample']+round(48000.*q['pin'])
        assert sample==round(q['time']*48000.)
        residual=(action['frame']-action['offset'])*800.-sample
        row=dict(**action,source=q['source'],schedule_sample=sample,
                 residual_frames=round(residual/800.,6))
        if measured is not None:
            m=measured[number]
            row.update(measured_delay_ms=m['delay_ms'],evidence=m['evidence'])
        rows.append(row)
    data=dict(clock=dict(fps=60,samples_per_frame=800),
              interpretation='offset is the intentional one-frame response following a Tab contact. residual_frames compares a visual state to its nearest source pin after subtracting that offset.',
              events=rows,largest_frame_difference=max(abs(q['residual_frames']) for q in rows))
    # The last sound is separate from the twelve individual page turns.
    # The center seam has a continuous relief curve with a fractional
    # station. Preserve that time instead of rounding the visual or sound.
    import re
    curve=(ROOT/'endfold.glsl').read_text('utf8')
    station=float(re.search(r'return ([0-9.]+)-96[.][*]pow[(]abs[(]2[.][*]u-1[.]',curve)[1])
    index=next(i for i,v in enumerate(cues) if v['action']=='Final seam lies flat')
    item=cues[index]
    pin=item['start_sample']+round(48000.*item['pin'])
    data['center_release']=dict(action=item['action'],source=item['source'],
        visual_station=station,scheduled_sample=pin,scheduled_frame=pin/800.,
        scheduled_lead_ms=round((station*800.-pin)/48.,4),
        display_frame=round(station),scheduled_nearest_frame=round(pin/800.))
    if measured is not None:
        m=measured[index]
        data['center_release'].update(measured_delay_ms=m['delay_ms'],evidence=m['evidence'])
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'contacts.json').write_text(json.dumps(data,indent=2),'utf8')
    print(len(rows),'visible events. Max schedule difference',data['largest_frame_difference'],'frames',flush=True)
    for r in rows[:8]:print(r,flush=True)
    return data
if __name__=='__main__':verify(ROOT/'research/trace-sound','draft-a')
