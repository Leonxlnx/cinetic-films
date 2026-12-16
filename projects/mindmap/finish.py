"""Assemble the signed cut and inspect every frame at 384 pixels wide.

This path is for the authored soundtrack. Use master.py --assemble with an
explicit --output for a local replacement, which has a different cue sheet.
"""
from preview import *
import json,re,time
from collections import Counter
import argparse

W,H=384,216
POSTER=2092
MOBILE=f'scale={W}:{H}:flags=area+accurate_rnd+full_chroma_int+full_chroma_inp:in_color_matrix=bt709:in_range=tv:out_range=full,format=bgr24'
NATIVE='scale=1920:1080:flags=accurate_rnd+full_chroma_int+full_chroma_inp:in_color_matrix=bt709:in_range=tv:out_range=full,format=bgr24'
def jpeg(path,image):
    options=[cv.IMWRITE_JPEG_QUALITY,97,cv.IMWRITE_JPEG_OPTIMIZE,1,cv.IMWRITE_JPEG_PROGRESSIVE,1]
    if hasattr(cv,'IMWRITE_JPEG_SAMPLING_FACTOR'):
        options.extend([cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    if not cv.imwrite(str(path),image,options):raise IOError(path)
def grab(path,f):
    seek=max(0,(f//60)-1)
    filt=f'select=eq(n\\,{f-seek*60}),'+NATIVE
    data=sp.check_output(['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','1',
        '-ss',str(seek),'-i',str(path),'-an','-vf',filt,'-frames:v','1','-fps_mode','passthrough',
        '-threads:v','1','-pix_fmt','bgr24','-f','rawvideo','-'])
    return np.frombuffer(data,'u1').reshape(1080,1920,3)
def parse(text):
    return [s.split(',')[5].strip() for s in text.splitlines() if s and not s.startswith('#')]
def crc(path):
    guard.budget(C,10)
    data=sp.check_output(['ffmpeg','-hide_banner','-v','error','-xerror','-threads','3','-filter_threads','1',
        '-i',str(path),'-map','0:v:0','-an','-fps_mode','passthrough','-pix_fmt','yuv420p',
        '-c:v','rawvideo','-threads:v','1','-f','framecrc','-'])
    return parse(data.decode('ascii'))
def contact(out,name,frames,pictures,n):
    if not frames:return
    data=[pictures[f] for f in frames]
    while len(data)%n:data.append(np.zeros_like(data[0]))
    jpeg(out/(name+'.jpg'),np.vstack([np.hstack(data[i:i+n]) for i in range(0,len(data),n)]))
def small(path,out,n=END_FRAME):
    out.mkdir(exist_ok=True,parents=True)
    check=out/'decode.txt'
    graph='[0:v]split=2[original][display];[display]'+MOBILE+'[phone]'
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-threads','3','-filter_complex_threads','2']
    if n!=END_FRAME:cmd+=['-t',f'{n/FPS:.8f}']
    cmd+=['-i',str(path),'-filter_complex',graph,
          '-map','[original]','-an','-fps_mode','passthrough','-pix_fmt','yuv420p',
          '-c:v','rawvideo','-threads:v','1','-f','framecrc',str(check),
          '-map','[phone]','-an','-fps_mode','passthrough','-pix_fmt','bgr24',
          '-c:v','rawvideo','-threads:v','1','-f','rawvideo','-']
    marks=[k['frame'] for k in sync.markers()]
    join=[q+i for q in PIECES[1:-1] for i in (-4,-1,0,3)]
    seconds=[*range(0,n,60),n-1]
    posters=sorted(set(SETS['poster'])|{frame(b) for b in (48.31,48.784,49.12,49.67,50.24,50.941,51.477)}|{POSTER})
    picks=set(join+marks+seconds+posters)
    from tests.motion import Watch
    tracker=Watch()
    steps=[];shots={};last=None;recent=[]
    with sp.Popen(cmd,stdout=sp.PIPE) as pipe:
        try:
            for i in range(n):
                if i%90==0:guard.budget(out,10)
                data=pipe.stdout.read(W*H*3)
                pic=np.frombuffer(data,'u1').reshape(H,W,3)
                if i in picks:shots[i]=pic.copy()
                tracker.add(i,pic)
                y=cv.cvtColor(pic,cv.COLOR_BGR2GRAY)
                level,spread=cv.meanStdDev(y)
                change=0.;hard=0.
                if last is not None:
                    d=cv.absdiff(last,y)
                    change=cv.mean(d)[0]
                    hard=float(cv.countNonZero(cv.compare(d,62,cv.CMP_GT)))/(W*H)
                steps.append(dict(frame=i,gray=round(level[0,0],3),spread=round(spread[0,0],3),
                                  difference=round(change,4),large_step=round(hard,6)))
                if last is not None and (len(recent)<12 or change>recent[-1][0]):
                    recent.append((change,i,np.hstack([before,pic])))
                    recent=sorted(recent,key=lambda x:-x[0])[:12]
                last=y;before=pic
            if pipe.stdout.read(1) or pipe.wait():raise IOError('Unexpected mobile decode length')
        except BaseException:
            pipe.terminate()
            raise
    checks=parse(check.read_text(encoding='ascii'))
    if len(checks)!=n:raise ValueError('Frame checksum count')
    if n==END_FRAME:
        contact(out,'contacts',marks,shots,4)
        contact(out,'seconds',seconds,shots,4)
        contact(out,'joins',join,shots,4)
        contact(out,'posters',posters,shots,4)
        jpeg(out/'changes.jpg',np.vstack([np.hstack([a[2] for a in recent[i:i+2]]) for i in range(0,len(recent),2)]))
    master.write(out/'mobile.json',dict(steps=steps,keys=dict(contacts=marks,seconds=seconds,joins=join,posters=posters)))
    summary=dict(frame_count=n,duplicates=[i for i in range(1,n) if checks[i]==checks[i-1]],
                 largest_changes=[i for v,i,p in recent],flat=[row['frame'] for row in steps if row['spread']<2.8],
                 max_large_change=max(steps,key=lambda row:row['large_step']))
    summary['reversals']=tracker.finish(out,'turn')
    return checks,summary
def compare(folder,merged):
    proof=[]
    for i in master.PANELS:
        l,r=master.bounds(i)
        path,receipt=master.piece_names(folder,i)
        values=crc(path)
        if len(values)!=r-l or values!=merged[l:r]:raise ValueError(f'Pixel mismatch in piece {i}')
        proof.append(dict(piece=i,first=l,last=r-1,checked=len(values),decoded='identical'))
        print('Piece',i,'identical',r-l,'frames',flush=True)
    return proof
def poster(path,frame_number):
    assert 0<=frame_number<END_FRAME
    photo=grab(path,frame_number)
    dest=ROOT/'poster.jpg'
    jpeg(dest,photo)
    check=cv.imread(str(dest),cv.IMREAD_COLOR)
    return dict(frame=frame_number,sha256=master.sha(dest),width=check.shape[1],height=check.shape[0],
                mean_error=round(float(cv.absdiff(check,photo).mean()),4))
def finish(folder,file,select):
    guard.budget(folder,10)
    score=master.checked_audio(folder)
    record=sync.events(folder)
    if not file.exists():master.assemble(folder,file)
    receipt=master.read(folder/(file.stem+'.mux.json'))
    assert receipt['sha256']==master.sha(file) and receipt['score']==master.sha(score) and not receipt['custom']
    for label in receipt['parts']:
        rec=master.checked_piece(folder,label['piece'])
        assert rec['sha256']==label['sha256'] and rec['signature']==label['signature']
    report=dict(file=file.name,sha256=receipt['sha256'],bytes=file.stat().st_size,
                level=meter(file),atoms=atoms(file),**master.check(file,END_FRAME,True))
    print('Native',report['sha256'],report['bytes'],report['level'],flush=True)
    report['measurements']=sync.measurements(file,folder,record)
    from tests import arrivals,lockup,bars,pitch,title_gate,physical,revision
    if (C/'release'/'score.wav').exists() and (C/'release'/'mix.json').exists():
        report['revision']=revision.verify(folder)
    report['recorded_effects']=physical.check(file,folder)
    report['source_offset']=bars.check(folder)
    report['color_attack']=arrivals.check(folder)
    written=[a['sample'] for pair in record['color_pairs'] for a in pair['notes']]
    if written!=report['color_attack']['onset_samples']:
        raise ValueError('The color accents and score do not match.')
    report['pitch']=pitch.compare(file,folder)
    report['title']=title_gate.validate(file,folder)
    report['mark']=lockup.check(folder,grab(file,END_FRAME-1))
    report['poster']=poster(file,select)
    scan=folder/'native'
    values,report['mobile']=small(file,scan)
    report['decoded']=compare(folder,values)
    report['credits']=master.sha(ROOT/'credits.md')
    report['cues']=master.sha(ROOT/'cues.json')
    master.write(folder/'native-check.json',report)
    level=report['level']
    if not (-15.<=level['lufs']<=-14. and level['dbtp']<=-1.2):raise ValueError('Recheck mix level')
    if report['measurements']['largest_pcm_offset_ms']>.15:raise ValueError('Recheck AAC alignment')
    print('Poster',report['poster'],flush=True)
    print('Mobile',report['mobile'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--poster',type=int,default=POSTER)
    p.add_argument('--photo-only',action='store_true')
    p.add_argument('--part',type=int,nargs='+')
    p.add_argument('--audio',action='store_true')
    p.add_argument('--defer',type=float,default=475.)
    args=p.parse_args()
    folder=C/'master';folder.mkdir(exist_ok=True,parents=True)
    file=ROOT/'final.mp4'
    start=time.monotonic()
    if args.photo_only:
        rec=master.read(folder/'native-check.json')
        assert rec['sha256']==master.sha(file)
        rec['poster']=poster(file,args.poster)
        master.write(folder/'native-check.json',rec)
        print(rec['poster'])
    else:
        if args.audio or (args.part and not file.exists() and not (folder/'mix.json').exists()):
            master.cue_audio(folder)
        if args.part:master.expose(folder,args.part)
        if time.monotonic()-start>args.defer:
            print('Finishing deferred to the next ticket',flush=True)
            raise SystemExit(0)
        finish(folder,file,args.poster)
    print('Finish time',round(time.monotonic()-start,2),flush=True)
