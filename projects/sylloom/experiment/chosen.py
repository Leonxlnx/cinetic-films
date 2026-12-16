"""Record the exact native B pictures selected for the two-bar insert."""
from comparison import *
from build import emit
from archive import test
test(PROJECT)
check()
shot=Version(SILK)
choice={}
for q in range(N):
    if not q%30:guard.budget(PROJECT,10)
    data=shot.shoot(VOID+q)
    choice[q]=hashlib.sha256(data.tobytes()).hexdigest()
    if q in (23,29,79,86):
        cv2.imwrite(str(EX/('chosen-'+str(q)+'.png')),data[:,:,:3])
assert len(set(choice.values()))==N
for q in range(N):
    assert choice[q]==hashlib.sha256(shot.shoot(LIVE+q).tobytes()).hexdigest()
emit(PROJECT/'cache'/'silk.choice.json',choice)
print('Selection fingerprints',len(choice),'replays',shot.phases,flush=True)
for old in ('final','preview'):
    file=PROJECT/'earlier'/(old+'.mp4')
    rows=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
      '-show_packets','-show_entries','packet=pts,dts,duration,flags','-of','json',str(file)]))['packets']
    assert all(int(rows[k]['pts'])==k*1000 and 'K'in rows[k]['flags'] for k in (VOID,LIVE,NEXT))
    print(old,'closed cuts',[(k,rows[k]['pts'],rows[k]['dts'])for k in (VOID,LIVE,NEXT)],flush=True)
test(PROJECT)
