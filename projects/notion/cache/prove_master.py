"""Dry controller test. Use throwaway text stand-ins to test resumability and revision checks."""
from pathlib import Path
import sys,tempfile,argparse
from unittest.mock import patch
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import master as m
print('Score receipt',m.current_score(),flush=True)
proof=m.inspect(D/'prev'/'v03.mp4',832,2850,True)
print('Presentation checked',proof['nb_frames'],flush=True)
args=argparse.Namespace(width=1920,crf=14,samples=0,draft=False,two_reels=False,variant='probe',only=None,per_turn=3,fresh=False)
key=m.signature(args)
print('Production key',key,flush=True)
with tempfile.TemporaryDirectory(dir=D/'cache') as folder:
    files=[Path(folder)/f'{i+1:02d}-{name}.mp4' for i,name in enumerate(m.CHAPTERS)]
    calls=[]
    def new_job(script,*opts):
        whence=opts.index('--batch')+1
        args.batch=opts[whence:]
        calls.append(args.batch[-1])
        m.render_turn(args,key,files)
    def draw(cmd,**kw):
        (D/cmd[cmd.index('--out')+1]).write_bytes(b'NO MEDIA TEST')
    with patch.object(m,'queued',new_job),patch.object(m.sp,'run',draw),patch.object(m,'inspect'),patch.object(m,'signature',return_value=key):
        m.schedule(args,key,files)
        assert calls==['0,1,2','3,4,5','6,7'],calls
        m.schedule(args,key,files)
        assert len(calls)==3
        files[3].write_text('simulated lost file')
        files[6].with_suffix('.json').write_text('{"code":"old"}')
        m.schedule(args,key,files)
        assert calls[-1]=='3,6'
        assert all(m.confirm(p,key,i) for i,p in enumerate(files))
        args.only=['plans','day','drag']
        args.fresh=True
        with patch.object(m.time,'monotonic',side_effect=[0.,0.,1050.,1050.,1050.,1050.,1170.,1171.,1250.]):
            m.schedule(args,key,files)
        assert calls[-2:]==['0,1,2','1,2'],calls
        print('Passed interrupt, invalid receipt, corrupt clip and resume.',calls)

