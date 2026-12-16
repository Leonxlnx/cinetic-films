"""Rehearse the full six-section edit at proxy size under one graphics context."""
import argparse,sys,time,json
from types import SimpleNamespace
from master import ROOT,NAMES,ART,output_folder,render_slice,assemble,digest,call,guard
def screen(o):
    from render import encode
    from fast import Fast
    if o.width>960:raise ValueError('Use master.py for separate high-resolution sections')
    folder=output_folder(o.key)
    o.out=ROOT/'review'/f'strava-{o.key}.mp4'
    o.mix=ROOT/'cache'/f'{o.mixkey or o.key}-mix.wav'
    if not o.mix.exists():call(sys.executable,'-u',ROOT/'score.py','--out',o.mix)
    t0=time.perf_counter()
    if o.sections:
        guard.budget(ROOT)
        e=Fast(o.width,quality=1,variant=7)
        def chapter(start,stop,path):
            item=SimpleNamespace(width=o.width,fps=60,first=start,last=stop,out=path,crf=o.crf,
                 samples=o.samples,shutter=o.shutter,instance=e)
            encode(item)
        for part in o.sections:
            o.section=part
            render_slice(o,folder,stream=chapter)
            print('Elapsed',round(time.perf_counter()-t0,1),'s',flush=True)
    if all((folder/(p+'.json')).exists() for p in NAMES):
        assemble(o,folder)
        if o.audit:call(sys.executable,'-u',ROOT/'pilot_audit.py',o.out)
        print(o.out,round(time.perf_counter()-t0,1),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='v3g')
    p.add_argument('--mixkey')
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--samples',type=int,default=3)
    p.add_argument('--shutter',type=float,default=152.)
    p.add_argument('--crf',type=int,default=15)
    p.add_argument('--sections',choices=NAMES,nargs='*',default=list(NAMES))
    p.add_argument('--audit',action='store_true')
    screen(p.parse_args())

