"""Audit one complete export while still inside the rendering ticket.

All decoded luma positions are inspected in order. A second output of that
same decoder photographs selected frames at native size for detail checks,
the cover and exact comparisons with independent random-access seeks.
"""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
import numpy as np
from PIL import Image
import struct, re, subprocess, json, csv
from build import CUTS,checksum,emit,note,validate
from timing import FPS, R, FRAMES
from finishline import LOCK
from reprise import LIVE,VOID,NEXT
from soundcheck import excerpts

POSTER=887
SILK_POSES=[2204,2211,2222,2242,2278,2285,2319,2326,2337,2357,2393,2400]
EXTRA=[0,16,68,95,109,128,141,154,220,238,270,329,353,451,457,501,582,654,701,803,817,
       875,884,927,1093,1138,1220,1369,1387,1421,1448,1470,1476,1480,1497,
       551,558,562,565,568,658,661,664,666,669,810,
       1563,1617,1640,1646,1656,1716,1767,1795,1807,1811,1817,1821,1823,1837,1842,1849,1853,
       1896,1899,1903,1906,1911,1917,1942,1956,1975,1982,1996,2067,2108,2148,2198,2199,2228,2257,
       2313,2314,2343,2372,2428,2429,2472,2506,2512,2517,2531,2543,2544,2573,2593,2601,2602,2636,2699]

def images(cut):
    plan=json.loads((P/'edit.json').read_text('utf-8-sig'))
    details=json.loads((P/'details.json').read_text('utf-8-sig'))
    points={row['sample']for row in plan}|{v[0]for v in details}|set(EXTRA)|{POSTER,cut.start,cut.stop-1}
    for row in plan:
        if 'line'in row:points.update([row['readable'],row['read_until']-1])
    points.update(SILK_POSES)
    return sorted(i for i in points if cut.start<=i<cut.stop)

def container(cut):
    path=cut.target
    atoms=[]
    with path.open('rb') as f:
        size=path.stat().st_size
        at=0
        while at+8<=size:
            f.seek(at)
            length,label=struct.unpack('>I4s',f.read(8))
            if length==1:length=struct.unpack('>Q',f.read(8))[0]
            if length==0:length=size-at
            assert length>=8
            tag=label.decode('ascii')
            atoms.append(tag)
            if tag=='moov':
                f.seek(at+8)
                moov=f.read(length-8)
            at+=length
    assert atoms.index('moov')<atoms.index('mdat')
    k=moov.index(b'colrnclx')+8
    nclx=struct.unpack('>HHHB',moov[k:k+7])
    assert nclx==(1,1,1,0),nclx
    cmd=['ffmpeg','-hide_banner','-threads','1','-i',str(path),'-map','0:v:0','-c','copy',
         '-bsf:v','trace_headers','-frames:v','1','-f','null','-']
    run=subprocess.run(cmd,capture_output=True,check=True)
    s=run.stderr.decode('utf-8','replace')
    names=['video_full_range_flag','colour_primaries','transfer_characteristics','matrix_coefficients',
        'frame_mbs_only_flag','num_units_in_tick','time_scale','fixed_frame_rate_flag']
    vui={}
    for name in names:
        key=re.search(r'\b'+name+r'\s+[01]+\s+=\s+(\d+)',s)
        if key:vui[name]=int(key[1])
    assert [vui.get(n)for n in names[:5]]==[0,1,1,1,1],vui
    assert vui.get('time_scale')==120*vui.get('num_units_in_tick',-1)
    return dict(order=atoms,nclx=list(nclx),vui=vui)

def packet_clock(cut):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_packets','-show_entries','packet=pts,duration,flags','-of','json',str(cut.target)]))
    samples=data['packets']
    assert len(samples)==cut.frames
    pts=sorted(int(row['pts'])for row in samples)
    assert pts==list(range(0,cut.frames*1000,1000))
    assert {int(r['duration'])for r in samples}=={1000}
    keys=[int(r['pts'])//1000+cut.start for r in samples if 'K' in r['flags']]
    return dict(frames=len(samples),time_base='1/60000',step=1000,keys=keys)

def rgb_filter():
    return 'scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:in_range=tv:out_range=full:in_color_matrix=bt709,format=rgb24'

def picture_dir(cut):return P/'proof'/(cut.name+'-frames')
def proof_path(cut,i):
    return picture_dir(cut)/f'frame-{i:04d}.png'

def find_clumps(frames,min_len=1):
    out=[]
    for f in frames:
        if out and f==out[-1][-1]+1:out[-1].append(f)
        else:out.append([f])
    return [[int(g[0]),int(g[-1])]for g in out if len(g)>=min_len]

def decode_all(cut,selected):
    # This is the only full video decode needed for this audit.
    d=picture_dir(cut)
    d.mkdir(exist_ok=True)
    raw=d/'take-%04d.png'
    select='+'.join(f'eq(n,{k-cut.start})'for k in selected)
    graph=(f'[0:v]split=2[a][b];[a]scale=480:270:flags=area,format=yuv420p,extractplanes=y[y];'
        f"[b]select='{select}',{rgb_filter()}[proof]")
    cmd=['ffmpeg','-v','error','-nostdin','-xerror','-err_detect','explode','-y',
        '-threads','2','-filter_complex_threads','1','-filter_threads','1','-i',str(cut.target),
        '-filter_complex',graph,
        '-map','[proof]','-c:v','png','-compression_level','3','-threads','1',
        '-fps_mode','passthrough','-start_number','0',str(raw),
        '-map','[y]','-c:v','rawvideo','-pix_fmt','gray','-threads','1',
        '-fps_mode','passthrough','-f','rawvideo','pipe:1']
    notes=P/'cache'/(cut.name+'.decode.log')
    rows=[];prev=None;hold=None;mute_rows={};repeats=[];still=[]
    with notes.open('wb') as err:
        proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=err,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        data=np.empty((270,480),np.uint8)
        try:
            while True:
                count=proc.stdout.readinto(memoryview(data).cast('B'))
                if count==0:break
                assert count==data.size,('partial position',count,data.size)
                k=cut.start+len(rows)
                if k%360==0:guard.budget(P,10)
                if prev is None:delta=0
                else:delta=cv2.mean(cv2.absdiff(data,prev))[0]
                value=cv2.mean(data)[0]
                low,high,_,_=cv2.minMaxLoc(data)
                rows.append([k,round(delta,6),round(value,5),int(low),int(high)])
                if prev is None:prev=data.copy()
                else:np.copyto(prev,data)
                if VOID<=k<LIVE:mute_rows[k-VOID]=data.copy()
                if LIVE<=k<NEXT and k-LIVE in mute_rows:
                    repeats.append(cv2.mean(cv2.absdiff(data,mute_rows[k-LIVE]))[0])
                if k==LOCK:hold=data.copy()
                if k>=LOCK and hold is not None:
                    diff=cv2.absdiff(data,hold)
                    still.append([cv2.mean(diff)[0],cv2.minMaxLoc(diff)[1]])
            ret=proc.wait()
            if ret:
                err.flush()
                raise RuntimeError(notes.read_text(errors='replace')[-1600:])
        except BaseException:
            if proc.poll() is None:proc.kill()
            proc.wait()
            raise
    assert len(rows)==cut.frames,(len(rows),cut.frames)
    for i,k in enumerate(selected):
        src=d/f'take-{i:04d}.png'
        assert src.is_file(),k
        src.replace(proof_path(cut,k))
    with (P/'proof'/(cut.name+'-cadence.csv')).open('w',newline='')as f:
        w=csv.writer(f)
        w.writerow(['film_frame','mean_abs_change','mean_luma','minimum_luma','maximum_luma'])
        w.writerows(rows)
    results=dict(decoded=len(rows),proof_count=len(selected),
        flat=[r[0]for r in rows if r[4]-r[3]<4],
        motionless=find_clumps([r[0]for r in rows[1:]if r[1]==0],5),
        quiet=find_clumps([r[0]for r in rows[1:]if r[1]<.002],12),
        strongest=[r[:2]for r in sorted(rows,key=lambda s:-s[1])[:12]])
    if repeats:
        assert len(repeats)==115
        results['replay']=dict(phases=len(repeats),mean_luma_difference=round(float(np.mean(repeats)),5),
            largest_mean_difference=round(float(max(repeats)),5))
    if still:
        assert len(still)==FRAMES-LOCK
        results['lock']=dict(first=LOCK,positions=len(still),seconds=round(len(still)/FPS,4),
            max_pixel_change=max(p[1] for p in still),max_mean_change=round(max(p[0]for p in still),6))
    return results

def seeking(cut,selected):
    out=[]
    queries={selected[len(selected)//5],selected[len(selected)//2],selected[-3],selected[-1]}
    if cut.frames==FRAMES:queries.update((VOID-1,VOID,LIVE-1,LIVE,NEXT-1,NEXT,LOCK))
    for frame in sorted(queries):
        # Ask for the first image at or after a point 0.2 ms before
        # this presentation. That is strictly between the previous and
        # target pictures even after rounding to a CLI microsecond.
        stamp=max(0,(frame-cut.start)/FPS-.0002)
        cmd=['ffmpeg','-v','error','-xerror','-ss',f'{stamp:.8f}','-threads','1','-filter_threads','1',
            '-i',str(cut.target),'-frames:v','1','-an','-vf',rgb_filter(),'-threads','1',
            '-c:v','rawvideo','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
        a=np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(cut.height,cut.width,3)
        b=np.array(Image.open(proof_path(cut,frame)).convert('RGB'))
        diff=cv2.absdiff(a,b)
        out.append(dict(frame=frame,identical=bool(not diff.any()),max_delta=int(np.max(diff))))
    return out

def signature_limits(cut):
    img=cv2.imread(str(proof_path(cut,LOCK)),cv2.IMREAD_COLOR)
    bg=np.array([49,25,38],np.int16)
    bright=np.max(abs(img.astype(np.int16)-bg),axis=2)
    x,y,w,h=cv2.boundingRect((bright>65).astype(np.uint8))
    center=[x+w*.5,y+h*.5]
    assert abs(center[0]-cut.width*.5)<1.9 and abs(center[1]-cut.height*.5)<1.9
    return dict(bounds=[x,y,x+w,y+h],center=center)

def color_patches(cut):
    # Confirm actual matrix/range behavior in flat passages as well as tags.
    from stage import rgb,INK,LILAC,PAPER,YOLK
    rows=[]
    for k,color in ((0,INK),(154,PAPER),(398,LILAC),(1105,YOLK),(2199,PAPER),(2602,INK)):
        patch=cv2.imread(str(proof_path(cut,k)))[14:53,15:55]
        decoded=np.median(patch,axis=(0,1))[::-1].astype(int)
        expected=np.array(rgb(color))
        error=int(np.max(abs(decoded-expected)))
        rows.append(dict(frame=k,expected=expected.tolist(),measured=decoded.tolist(),max_error=error))
        assert error<=7,rows[-1]
    return rows

def sheet(cut,frames,name,w=384,cols=4):
    h=w*9//16
    grid=np.full((((len(frames)+cols-1)//cols)*(h+23),cols*(w+2),3),(26,19,23),np.uint8)
    for j,k in enumerate(frames):
        x=j%cols*(w+2); y=j//cols*(h+23)
        b=cv2.imread(str(proof_path(cut,k)),cv2.IMREAD_COLOR)
        grid[y:y+h,x:x+w]=cv2.resize(b,(w,h),interpolation=cv2.INTER_AREA)
        cv2.putText(grid,f'{k}   {k/60:.2f} s',(x+5,y+h+16),cv2.FONT_HERSHEY_SIMPLEX,.42,(213,208,210),1,cv2.LINE_AA)
    cv2.imwrite(str(P/'proof'/(name+'.png')),grid)
def album(cut,selected):
    for i in range(0,len(selected),20):
        sheet(cut,selected[i:i+20],cut.name+f'-sheet-{i//20+1:02d}')
    if cut.name=='final':
        from io import BytesIO
        image=BytesIO()
        with Image.open(proof_path(cut,POSTER)) as cover:
            cover.convert('RGB').save(image,format='JPEG',quality=97,subsampling=0,optimize=True)
        dst=P/'poster.jpg'
        if not dst.exists()or dst.read_bytes()!=image.getvalue():dst.write_bytes(image.getvalue())
        sheet(cut,[2199,2204,2211,2222,2228,2242,2257,2278,2285,2314,2319,2326,2337,2343,2357,2372,2393,2400],
              'final-strand',320,3)
        return dict(frame=POSTER,bytes=(P/'poster.jpg').stat().st_size,sha256=checksum(P/'poster.jpg'))

def verify(cut):
    guard.budget(P,10)
    path=cut.target
    note(cut,'checking')
    streams=validate(cut,path)['streams']
    spec=dict(title='Sylloom',file=path.name,bytes=path.stat().st_size,sha256=checksum(path),
        resolution=[cut.width,cut.height],frame_rate=streams[0]['avg_frame_rate'],
        duration=float(streams[0]['duration']),audio_duration=float(streams[1]['duration']),
        starts=[float(z['start_time'])for z in streams],pixel_format=streams[0]['pix_fmt'],
        video_profile=streams[0]['profile'],audio_profile=streams[1]['profile'],
        audio_rate=int(streams[1]['sample_rate']),audio_channels=int(streams[1]['channels']),
        audio_bps=int(streams[1]['bit_rate']))
    spec['container']=container(cut)
    spec['clock']=packet_clock(cut)
    spec['sound']=excerpts(path,cut)
    checkpoints=images(cut)
    spec['picture']=decode_all(cut,checkpoints)
    spec['seeking']=seeking(cut,checkpoints)
    if cut.frames==FRAMES:
        from edges import boundaries
        from mobile_open import review as mobile_read
        spec['mobile_opening']=mobile_read(cut)
        spec['logo']=signature_limits(cut)
        spec['patches']=color_patches(cut)
        boundaries(cut)
        if cut.name=='final':
            from contact_print import print_crops
            print_crops(True)
    spec['poster']=album(cut,checkpoints)
    emit(P/'proof'/(cut.name+'-verification.json'),spec)
    note(cut,'verified',decoded=spec['picture']['decoded'],LUFS=spec['sound']['LUFS'],
        dBTP=spec['sound']['dBTP'],seeked=[r['identical']for r in spec['seeking']])
    if not all(r['identical']for r in spec['seeking']):
        raise AssertionError('Check the random-access comparisons in the report.')
    return spec

if __name__=='__main__':verify(CUTS[sys.argv[1]])
