"""Produce a scored proof or master with one continuous, frame-indexed camera.

Run through projects/queue_run.py after the hands-on design period.
With no arguments this script only describes the intended timing.
"""
from delivery import *
from packetcheck import certify_file,digest
from printcheck import Book,scan,measure_details
from scope import Chronicle
from ink import Canvas
from soundprint import Spectrum
import soundcheck
import replay
import gc
import platform

def version(stock):
    # Rebuild evidence contains project-relative paths only.
    inputs=sorted([*ROOT.glob('*.py'),*ROOT.glob('gl/*'),*ROOT.glob('wave/*.js'),
        ROOT/'wave'/'record.json',ROOT/'art'/'geist.ttf',ROOT/'art'/'geistmono.ttf',
        ROOT/'web'/'asterisk.svg',ROOT/'edit.json',ROOT/'details.json',ROOT/'cues.json',
        ROOT/'mix.wav',ROOT/ENCODED_SCORE,ROOT/'public.txt'])
    hashes={p.relative_to(ROOT).as_posix():digest(p) for p in inputs if p.is_file()}
    return dict(edition=asdict(stock),python=platform.python_version(),sha256=hashes)

def emit(stream,data):
    view=memoryview(data)
    while len(view):
        n=stream.write(view)
        if n is None or n<=0:raise BrokenPipeError('FFmpeg closed the image stream')
        view=view[n:]

def expose(stock):
    used=budget()
    editorial()
    args=command(stock)
    prefix='test/'+stock.name+'-'
    record=version(stock)
    record.update(start=now(),run=[],project_mib=round(used/2**20,2))
    exportjson(prefix+'build.json',record)
    print('DRAW',stock.name,stock.start,stock.stop-1,stock.w,stock.h,'start',record['start'],flush=True)
    clock=Chronicle(stock,'source')
    book=Book(stock,'source')
    started=time.perf_counter()
    canvas=Canvas(stock.w)
    music=Spectrum(canvas)
    record['renderer']=canvas.gl.info.get('GL_RENDERER')
    log=Path(prefix+'write.log')
    try:
        with log.open('wb') as errors:
            proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=errors,bufsize=0)
            try:
                draw=analysis=pipe=.0
                for j,f in enumerate(range(stock.start,stock.stop)):
                    if j%120==0:guard.budget(ROOT,10)
                    tick=time.perf_counter()
                    canvas.start(f)
                    replay.show(canvas,music,f)
                    data=canvas.bytes()
                    assert len(data)==stock.raw
                    exposed=time.perf_counter()
                    clock.add(f,data)
                    book.accept(f,data)
                    measured=time.perf_counter()
                    emit(proc.stdin,data)
                    stamp=time.perf_counter()
                    draw+=exposed-tick
                    analysis+=measured-exposed
                    pipe+=stamp-measured
                    done=j+1
                    if done in (1,60) or done%300==0 or done==stock.count:
                        elapsed=stamp-started
                        speed=done/elapsed
                        left=(stock.count-done)/speed
                        phase=dict(through=f,utc=now(),elapsed=round(elapsed,3),
                            exposure=round(draw,3),checks=round(analysis,3),pipe=round(pipe,3),
                            fps=round(speed,2),approx_left_seconds=round(left,1))
                        record['run'].append(phase)
                        exportjson(prefix+'build.json',record)
                        print(stock.name,done,'of',stock.count,'in',round(elapsed,1),'sec.',
                              round(speed,1),'fps. Roughly',round(left),'seconds to end of picture input.',flush=True)
                    if done==stock.count or done%900==0:canvas.gpu()
                proc.stdin.close()
                code=proc.wait(timeout=180)
            except BrokenPipeError:
                proc.wait(timeout=45)
                raise RuntimeError(log.read_text(encoding='utf8',errors='replace')[-2500:]) from None
            finally:
                if not proc.stdin.closed:
                    try:proc.stdin.close()
                    except OSError:pass
                if proc.poll() is None:proc.kill();proc.wait()
    finally:canvas.release()
    if code or log.stat().st_size:
        raise RuntimeError(f'Encoding {stock.name}, code {code}\n'+log.read_text(encoding='utf8',errors='replace')[-2900:])
    source=clock.finish()
    book.finish()
    record.update(finish=now(),total=round(time.perf_counter()-started,3),source=source)
    exportjson(prefix+'build.json',record)
    print('Drawn to',stock.temporary.name,'in',record['total'],'s.',flush=True)
    del canvas,music,book,clock
    gc.collect()
    budget()

def check(stock,commit=False):
    budget()
    path=stock.temporary if commit else stock.output
    assert path.is_file(),path.name
    transport=certify_file(stock,path)
    image=scan(stock,path)
    error=measure_details(stock)
    audio=soundcheck.verify(stock,path)
    report=dict(name=stock.name,transport=transport,picture=image,sound=audio,gesture_errors=error,
        checked=now(),target=stock.path)
    if stock.hero:
        poster=image['display']['individual']['poster']
        staged=Path('test/decoded-poster.jpg')
        assert staged.is_file() and poster['sha256']==digest(staged)
        agrees=readjson('test/final-matches.json')
        assert len(agrees)==len(readjson('cues.json'))==24
        exportjson('test/matches-to-release.json',agrees)
    if commit:
        # Keep a previously accepted edition available if an updated render or
        # any validation path fails. The commit itself stays in this folder.
        stock.temporary.replace(stock.output)
    if stock.hero:
        staged.replace(ROOT/'poster.jpg')
        Path('test/matches-to-release.json').replace(ROOT/'matches.json')
    exportjson('test/'+stock.name+'-verified.json',report)
    print('VERIFIED',stock.name,'at',report['checked'],
          'picture count',image['count'],'level',audio['integrated'],'LUFS',
          f"{transport['bytes']/1048576:.2f} MiB",transport['sha256'],flush=True)
    if stock.complete:
        print('Review','proof/'+stock.name+'-board.jpg','matches',audio['matched'],'of',audio['count'],
              'largest event offset',audio['max_abs_event_ms'],'ms',flush=True)
    if stock.hero:print('Poster',poster,flush=True)
    budget()
    return report

def make(stock):
    expose(stock)
    return check(stock,True)

def main(argv):
    if not argv:
        describe()
        return
    action=argv[0]
    if action=='verify':
        check(BY_NAME[argv[1]])
    elif action=='recover':
        check(BY_NAME[argv[1]],True)
    elif action in ('motion','dailies'):
        for stock in (INK,CONTACT):make(stock)
        if action=='dailies':make(PREVIEW)
    elif action in BY_NAME:
        make(BY_NAME[action])
    else:raise ValueError('Choose motion, ink, contact, preview, dailies, final, verify or recover.')
if __name__=='__main__':main(sys.argv[1:])
