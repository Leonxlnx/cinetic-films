"""Editorial landmarks, relative to the 60 Hz native picture."""
from projection import *
import siding as B
def notes():
    plan=[]
    def add(f,kind,label,motion,carry='',read=None,sample=None,feature=None):
        row=dict(frame=f,kind=kind,label=label,motion=motion)
        if carry:row['carry']=carry
        if read is not None:row['readable']=read
        if sample is not None:row['sample']=sample
        if feature:row['feature']=feature
        plan.append(row)
    add(0,'context','The train goes straight to Pier 8.','accelerate',read=0,sample=12)
    add(72,'copy','The missing station becomes a question.','recompose','the H on the last carriage',112,133)
    add(178,'effect','The question opens onto the skipped stop.','part','the question mark’s dot',214,241)
    add(263,'action','Mark the gap in the browser preview.','outline','the gray station marker',317,337,'Annotate')
    add(351,'effect','The marked area becomes a comment attachment.','crop','the blue pin',403,390)
    add(405,'action','Ask Codex to add Harbor and test the replay.','assemble','the attached comment',440,467,'Codex chat')
    add(486,'product','The thread identifies the two ends of the direct line.','answer','the Line 2 request',517,543)
    add(567,'effect','The file opens and two station names form a route.','separate','the file link and the two names',603,609)
    add(615,'effect','The names settle into code as the pin curves into the margin.','typeset','the same two stops',656,650)
    add(664,'action','Add Harbor between the stops in route.js.','insert','the pin becomes an addition sign',710,720,'Code edit')
    add(729,'effect','The added line opens into the three-stop route.','unfold','the three station literals',775,783)
    add(789,'action','Two names and one stop marker build a replay assertion.','transfer','the station literals and the assertion dot',852,876,'Test edit')
    add(902,'effect','The assertion dot opens a terminal and the underline turns into rail.','expand','the dot and underline',954,933)
    add(956,'result','The train reaches Harbor as the test passes.','brake','the terminal track',1044,1074,'Local test')
    add(1097,'effect','The terminal train carries the result into Browser.','slide','one train and one continuous track',1161,1133)
    add(1164,'product','The thread shows two edited files and the review control.','settle','the repaired thread',1178,1222,'Review')
    add(1268,'result','The line bends down to the waiting station.','divert','the preview train and its track',1323,1348,'Browser')
    add(1372,'result','Service resumes along the repaired line.','depart','the train leaving Harbor',1398,1424)
    add(1536,'effect','A strip of relief follows the rail through the map.','raise','the same projected line',1665,1617)
    add(1666,'result','The train descends through a model town and stops at Harbor.','follow','the train and station axis',1906,1994)
    add(2038,'effect','Two sails open into a waterfront print.','unfold','the mast and rail angle',2086,2067)
    add(2088,'result','The train crosses the evening viaduct.','cross','the matched train bearing',2088,2148)
    add(2218,'effect','A pier passes in front of the train.','wipe','the near pier',2255,2238)
    add(2266,'result','Harbor joins the diagram above the carriage.','arrive','the line from the opening',2312,2328)
    add(2341,'result','The doors open onto two moving harbor views.','open','the station and the train',2371,2390)
    add(2412,'copy','Next stop, Harbor.','resolve','the station marker becomes a full stop',2454,2486)
    add(2533,'brand','The route resolves into a single centered emblem.','lock','the full stop at the end of Harbor',2592,2646)
    for i,item in enumerate(plan):
        for k in ('readable','sample'):
            if k in item:assert item['frame']<=item[k]<(plan[i+1]['frame'] if i<len(plan)-1 else TOTAL)
    return plan

def marks():
    points=[]
    def point(f,x,y):
        x,y=int(round(x)),int(round(y))
        assert 0<=x<WIDTH and 0<=y<HEIGHT,(f,x,y)
        points.append([f,x,y])
    point(72,*O.detachment(72)[:2])
    point(209,*O.question_dot(209)[:2])
    point(319,960,649)
    x,y,k=U.annotation_pose(377)
    point(377,x,y-41*k)
    point(612,*C.latch(612))
    point(679,*C.latch(679))
    point(813,*B.position(813,1)[:2])
    point(922,*T.OPERATOR)
    point(1032,T.TARGET_X,T.TARGET_Y)
    point(1139,1465,561)
    _,x,y,k=T.lay(1323)
    point(1323,x,y+35*k)
    f=1608
    point(f,*H.project(V.shot(f),(*H.where(V.distance(f))[:2],V.rising_track(f))))
    point(2076,*D.rolling(2076)[:2])
    point(2369,E.arriving(2369)-(501-160)*E.K,E.Y)
    point(2592,960,540)
    return points

if __name__=='__main__':
    data=notes();items=marks()
    for file,value in [('edit.json',data),('details.json',items)]:
        (P/file).write_text('[\n  '+',\n  '.join(json.dumps(item,ensure_ascii=False) for item in value)+'\n]\n',encoding='utf-8')
    print(len(data),'beats',len(items),'gestures',items)

