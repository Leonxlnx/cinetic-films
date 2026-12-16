"""Record the inputs to the approved render. Source revisions can be checked without rendering.
This script never replaces a movie. Freeze needs the reviewed export and is write-once.
"""
import json,sys,hashlib,os
from pathlib import Path
import export as ex
from studio import P,Q,D,A,ROOT
from machine import Engine,gl
import guard
lock=P/'master-inputs.json'
path=D/'proof-final-8443210bafdf.json'
PRESET=['fine','14.5','1.3333333333']
def digest(file):
    with open(file,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def scan():
    assert not lock.exists()
    assert os.getenv('CINETIC_JOB_CAPPED')=='yes'
    meta=json.loads(path.read_text('utf8'))
    assert digest(Q/'final.mp4')==meta['sha256']
    assert meta['music']==digest(Q/'proof.m4a')
    assert all(digest(P/n)==v for n,v in meta['code'].items())
    assert meta['mode']==PRESET[0] and meta['size']==[2560,1440] and meta['scale']==float(PRESET[2])
    seen=set()
    def trace(event,args):
        if event!='open' or not isinstance(args[0],str):return
        file=Path(args[0])
        if file.suffix in ('.tex','.flt','.glsl','.vert','.png') and file.is_relative_to(P):
            seen.add(file)
    ctx=gl.create_standalone_context(require=330)
    guard.budget(P,10)
    sys.addaudithook(trace)
    # Go through the actual render graph, including both sides of the nested transitions.
    frames=sorted({*ex.FENCE,*ex.STOP,30,190,218,360,439,471,520,612,701,792,850,899,1008,1040,1237,
                   1351,1502,1582,1689,1711,1757,1897,1947,2025,2110,2201,2250,2314,2377,2581}-{2700})
    parking=ctx.simple_framebuffer((1,1))
    parking.use()
    fences=sorted(ex.FENCE)
    with_sources={}
    for lo,hi in zip(fences,fences[1:]):
        seen.clear()
        with Engine(192,108,ctx=ctx) as e:
            for i in [f for f in frames if lo<=f<hi]:
                assert len(ex.expose(e,i,'preview'))==192*108*4
            ctx.finish()
            assert ctx.error=='GL_NO_ERROR'
            parking.use()
        with_sources[str(lo)]=sorted(f.relative_to(P).as_posix() for f in seen)
    parking.release()
    ctx.release()
    active=set(t for array in with_sources.values() for t in array)
    assert 'source/typeset.flt' in active and 'source/inkpost.flt' in active
    assert 'source/people.png' not in active
    assert not any(t in active for t in ('replies.glsl','source/dialogue.tex','source/pin.tex','source/mention.tex'))
    src_set={P/t for t in active}|{Q/'public.txt',Q/'proof.m4a',P/'machine.py',P/'export.py',P/'studio.py',Q.parent/'guard.py',ROOT/'cinetic-studio/scripts/lettering.py'}
    notes={Q/fn for fn in ('edit.json','cues.json','details.json','matches.json','poster.jpg','effects.wav','music.wav','master.wav','credits.md')}
    rec=lambda group:{f.relative_to(ROOT).as_posix():digest(f) for f in sorted(group)}
    report={'source':rec(src_set),'finishing':rec(notes),'master':meta['sha256'],'code':PRESET,
              'picture':meta['size'],'samples':meta['samples'],'cuts':sorted(ex.STOP),
              'sample_frames':frames,'graph':with_sources}
    lock.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(len(active),'visual sources',len(frames),'diagnostic frames',len(with_sources),'sections')
def check():
    record=json.loads(lock.read_text('utf8'))
    assert record['code']==PRESET
    errors=[]
    for category in ['source','finishing']:
        for k,d in record[category].items():
            f=ROOT/k
            if not f.is_file() or digest(f)!=d:errors.append(k)
    if not (Q/'final.mp4').is_file() or digest(Q/'final.mp4')!=record['master']:errors.append('final.mp4')
    if errors:raise SystemExit('Different from the approved render\n'+'\n'.join(errors))
    print('Approved inputs, mix, checks and movie match',record['master'])
if __name__=='__main__':
    if sys.argv[1:]==['freeze']:scan()
    elif sys.argv[1:] not in ([],['check']):raise SystemExit('Usage: locked.py [check|freeze]')
    check()
