"""Story and verification marks, in native zero-based frame positions."""
from machine import *
from media import jsonfile
import opening,answer,wetprint,computer,study,return_to_subject,finale,spray
from frame import *
from soundtrack import write_cues
from media import SCORE

EDITS=[]
def beat(frame,kind,label,carry,motion,readable,sample,feature=None,read_until=None):
    data=dict(frame=frame,kind=kind,label=label,carry=carry,motion=motion,readable=readable,sample=sample)
    if feature:data['feature']=feature
    if readable is None:data.pop('readable')
    if read_until is not None:
        assert readable is not None and readable<read_until<=2700
        data['read_until']=read_until
    EDITS.append(data)

beat(0,'effect','A dark patch lets one word through','the unlit patch of soap','reveal',13,24)
beat(43,'copy','The bubble completes the question','Why keeps its screen position','reflow',64,95)
beat(129,'action','The subject becomes the attached image','the same moving bubble','crop',167,202,'Image upload')
beat(254,'action','Send the question to Search','the exact question line','submit',282,293,'Web search',read_until=488)
beat(303,'result','Find the explanation and its citation','the web activity under the question','answer',347,374,'Cited answers',read_until=495)
beat(390,'action','Check the selected claim','the complete answer sentence','select',435,473,'Check sources')
beat(488,'result','Read the supporting passage','the citation expands beneath the claim','expand',525,577,'Supporting sources',read_until=648)
beat(608,'effect','The same quotation leaves the page','the highlighted quotation','release',None,632)
beat(643,'effect','A silver film grows from the word darkest','the source highlight','spread',659,697)
beat(709,'effect','The dark letters open onto thinnest','the disappearing reflection','drain',744,765,read_until=819)
beat(800,'product','The remaining line opens into a follow-up','the last narrow strip of liquid','open',833,844,'Follow-up questions')
beat(852,'action','Ask Computer to show the answer in 3D','the prompt line stays registered','switch',902,953,'Computer')
beat(1028,'result','Computer presents the 3D bubble','the request for a 3D view','show',1028,1047,'Inline visualizations')
beat(1062,'effect','The front of the sphere falls away','the same entire bubble','slice',1119,1129)
beat(1186,'effect','Enter the cut edge and follow the light','the wet crest lands on the same axis','trace',1272,1309)
beat(1355,'effect','Light splits at the outside face','the leading edge of the light','reflect',1363,1375)
beat(1387,'effect','The inner reflection takes the longer path','the moving point inside the liquid','return',1423,1444)
beat(1482,'result','See both reflections together','the two outgoing paths','separate',1532,1568,'Inline 3D explanation',read_until=1637)
beat(1588,'action','Thin the liquid and bring the paths together','the control first seen below the bubble','drag',1603,1670,'Generated thickness control',read_until=1804)
beat(1698,'result','The two reflections can cancel','the reflected light beside the final words','extinguish',1803,1838,'Inline 3D explanation',read_until=1903)
beat(1862,'product','Follow the explanation back to its answer','the sentence holds its position across the cut','reflow',1923,1985,'Computer thread')
beat(2052,'effect','Watch the words pass into the dark spot','the words from the answer','invert',2070,2159)
beat(2199,'effect','The dark spot is still changing','the spot occupies the place of the words','thin',2199,2260)
beat(2326,'context','Return to the entire bubble','the patch on the upper surface','cut',2326,2380)
beat(2420,'effect','The wet rim draws away from the puncture','the first dark patch tears','rupture',2430,2454)
beat(2505,'brand','The last film retracts past the Perplexity symbol','the path of the tear','uncover',int(finale.LOCK),2640)

def proof_points():
    f=10
    why=opening.why_location(f)
    # Right edge of the inline subject as the second phrase emerges.
    orb=opening.shell_props(51)
    cy=orb['center'][1]
    cx=orb['center'][0]+orb['radius']
    # The rim at the measured text baseline, as the photo opens.
    f=149
    curve_y=mix(opening.PHRASE_BASE,opening.TY,curve(f,134,173,(.53,.022,.18,1.)))
    zz=opening.aperture_pts(f)
    region=[p for p in zz if p[0]>opening.shell_props(f)['center'][0]]
    cross=min(region,key=lambda p:abs(p[1]-curve_y))
    # Supporting action at its pressed position.
    mx=answer.LEFT+answer.C_WIDTH-116.*answer.SCALE+61.*answer.SCALE*.982
    my=answer.CLAIM_Y-100.
    x,y,w,h,r=answer.source_rect(500)
    # Wet word release, cursorless mode press, the center of the cut.
    mode=(computer.PX+(52.+159.)*computer.Z,computer.PY+(computer.HEI-28.6)*computer.Z)
    cap=computer.sphere_pose(1119)
    front=computer.split(1119,cap)
    # At z=0 the front lip's top edge is one of its vertical extrema.
    cut=front['extra'][3]
    axis=front['radius']*(cos(front['pose'])*(1.-sqrt(max(0.,1.-cut*cut)))+cut*sin(front['pose']))
    cap_touch=(front['center'][0]-axis*sin(front['squeeze']),front['center'][1]+axis*cos(front['squeeze']))
    def touch(f,kind):
        lens=study.camera(f)
        path=study.solve(study.thickness(f),lens.mag,lens.angle)
        return lens.point(getattr(path,kind))
    arrived=return_to_subject.signal(2069)
    shell=finale.hero(2420)
    old=shell['center']
    puncture=tuple(u+shell['radius']*v for u,v in zip(old,shell['aim']))
    regions=[
        (10,*why),(51,cx,cy),(149,*cross),(488,mx,my),(500,x+24.,y),
        (711,958.,535.),(880,*mode),(1119,*cap_touch),
        (1355,*touch(1355,'a')),(1387,*touch(1387,'b')),(1418,*touch(1418,'c')),
        (1798,*touch(1798,'a')),(2069,arrived.x,arrived.y),(2420,*puncture),(2517,956.,548.)]
    regions=[[f,round(x),round(y)] for f,x,y in regions]
    assert len(regions)<=15
    assert all(0<=f<2700 and 0<=x<1920 and 0<=y<1080 for f,x,y in regions)
    return regions

def commit():
    assert EDITS[0]['frame']==0 and EDITS[-1]['kind']=='brand'
    for i,b in enumerate(EDITS):
        end=2700 if i==len(EDITS)-1 else EDITS[i+1]['frame']
        if 'readable' in b:
            assert b['frame']<=b['readable']<end,b
            assert b['readable']<b.get('read_until',end)<=2700,b
        assert b['frame']<=b['sample']<end,b
    marks=proof_points()
    jsonfile(P/'details.json',marks)
    jsonfile(P/'edit.json',EDITS)
    cues=write_cues(SCORE)
    print(len(EDITS),'beats,',len(cues),'contacts,',len(marks),'regions')
    print(marks)
if __name__=="__main__":commit()
