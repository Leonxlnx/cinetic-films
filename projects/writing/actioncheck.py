"""Read the actual pointer, menu boxes, selection and bullet margins in the finished camera."""
from bridges import project_flat,Measured
from movie import *
from receipt import save,jsonread
import argparse

def command(t):
    state=controls(t)
    cam=lens(t)
    cursor=state['cursor']
    label=np.array([M.POP_X+34.65,M.POP_Y+184.76])
    right=label+[g.width('Key Points',10.06,'Text',-.011),0.]
    corners=np.array([[M.POP_X+x,M.POP_Y+y]for x in [12.,185.] for y in [175.03,194.49]])
    projected=project_flat(cam,corners)
    inside=bool(((cursor>=corners.min(axis=0))&(cursor<=corners.max(axis=0))).all())
    onscreen=bool(((projected>=0.)&(projected<=[1920.,1080.])).all())
    visible=project_flat(cam,[label+[.0,-6.],right+[.0,6.]])
    full=bool(((visible>=0.)&(visible<=[1920.,1080.])).all())
    return dict(seconds=t,screen_xy=project_flat(cam,cursor).tolist(),cursor_in_document=cursor.tolist(),
                hover=float(state['hover'][2]),label_end=right.tolist(),cursor_clearance_em=float((cursor[0]-right[0])/10.06),
                em_390px=float(cam[2]*10.06*390./1920.),cursor_inside=inside,box_visible=onscreen,label_visible=full)
def audit(o):
    track=[]
    for f in range(447,542):
        state=controls(f/60.)
        row,left,last,tint=state['selection']
        track.append(dict(frame=f,line=int(row),left=left,end=last))
    assert track[0]['line']==7 and track[-1]['line']==0 and abs(track[-1]['left']-M.X)<.001
    assert {q['line']for q in track}==set(range(8))
    assert all((b['line'],b['left'])<=(a['line'],a['left']) for a,b in zip(track,track[1:]))
    menu=controls(10.5)
    delta=menu['cursor']-np.array([M.HOVER_X,M.HOVER_Y])
    assert np.abs(delta[0])<9. and np.abs(delta[1])<7.
    assert menu['hover'][0]>.98 and menu['pointer'][1]>.99
    hover=[command(i/60.)for i in range(695,901)]
    first=next(e for e in hover if e['cursor_inside'])
    assert all(e['cursor_inside']for e in hover if e['hover']>.1)
    click=hover[-1]
    assert click['cursor_inside']and click['label_visible'] and click['cursor_clearance_em']>.05
    clear_time=sum([e['cursor_clearance_em']>.2 and e['label_visible']and e['cursor_inside'] for e in hover])/60.
    print('Button center error in document units',delta,'label em at 390',round(click['em_390px'],2),flush=True)
    print('Cursor enters',first['seconds'],'Key Points clearance',round(click['cursor_clearance_em'],2),'em. Clear',round(clear_time,2),'s')
    report=dict(selection=track,menu_cursor_delta=delta.tolist(),keypoints=hover,clicked=click,first_inside=first,
                clear_label_time_s=clear_time)
    periods=Measured()
    landings=[]
    for i,local in enumerate(LAND):
        pos,r,heat,weight=periods.point(local,i)
        anchor,em=periods.position(local,i)
        row=anchor+em*DEST
        err=np.linalg.norm(pos-row)
        landings.append(dict(frame=round((local+26.25)*60.),word=DETAILS[i],local_xy=pos.tolist(),offset=float(err)))
        assert err<.001
    report['bullet_landings']=landings
    if o.cues:
        score=jsonread(V/(o.cues+'-cues.json'))
        sounds={item['action']:item['frame']for item in score}
        for key,f in [('Writing Tools · release',630),('Key Points · release',900)]+[
                (f'Bullet {i+1} settles',row['frame'])for i,row in enumerate(landings)]:
            if key not in sounds or sounds[key]!=f:raise ValueError((key,f,sounds.get(key)))
        report['cue_file']=o.cues
    save(V/'actions.json',report)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cues',default='a2')
    audit(p.parse_args())

