"""Reproduce the two-bar revision, with all other samples kept bit-for-bit.

The old cut has closed IDRs on the required beats. Keep both of its outer
video ranges and its complete AAC track. Regenerate only the two bars from
the revised frame source and check every packet before delivery.
"""
from build import *
from timing import f
import shutil


A=P/'earlier'
C=P/'cache'
FIRST=f(76); SECOND=f(80); LAST=f(84)
assert (FIRST,SECOND,LAST)==(2199,2314,2429)
ORIGINAL='626daa2956f9eeed580f57fc9963c13d8875517ae16b630354b18b7802b25516'
def read(path):return json.loads(path.read_text('utf-8-sig'))

class Bars(Cut):
    @property
    def target(self):return C/(self.name+'.mp4')

def assets():
    guard.budget(P,10)
    inventory=read(A/'inventory.json')
    for name,row in inventory.items():
        assert checksum(A/name)==row['sha256'],name
    assert checksum(A/'final.mp4')==ORIGINAL
    frozen=['poster.jpg','public.txt','credits.md','cues.json','matches.json',
        'cache/program.wav','cache/pressure.npz','cache/release-edit.json','cache/effects.json',
        'cache/music.wav','cache/effects.wav','art/mark.svg','art/lockup-on-plum.svg',
        'finishline.py','timing.py','stage.py']
    for name in frozen:
        assert checksum(P/name)==inventory[name]['sha256'],name
    return dict(archive_verified=len(inventory),unaltered_inputs=frozen)

def run(args):
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-nostdin','-y',
        '-threads','1','-filter_threads','1']+list(map(str,args))
    subprocess.run(cmd,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))

def samples(path,media='v:0'):
    keys='codec_name,profile,time_base,extradata_hash,width,height,level,pix_fmt,color_range,color_space,color_transfer,color_primaries'
    call=['ffprobe','-v','error','-threads','1','-select_streams',media,'-show_streams',
        '-show_packets','-show_entries','stream='+keys+':packet=pts,dts,duration,size,flags,pos,data_hash',
        '-show_data_hash','sha256','-of','json',str(path)]
    data=json.loads(subprocess.check_output(call))
    profile=data['streams'][0]
    spec={k:profile[k]for k in keys.split(',')if k in profile}
    assert spec.get('extradata_hash','').startswith('SHA256:')
    return spec,data['packets']

def verify_part(path,start,count,codec):
    spec,rows=samples(path)
    assert codec==spec,('parameter sets differ',path.name,spec,codec)
    assert start in (0,FIRST,LAST)
    assert len(rows)==count,(path.name,len(rows),count)
    assert all(int(item['dts'])==(i-2)*1000 for i,item in enumerate(rows)),path.name
    assert sorted(int(row['pts'])for row in rows)==list(range(0,count*1000,1000)),path.name
    assert 'K'in rows[0]['flags']
    return rows

def nals(path,row):
    with path.open('rb') as source:
        source.seek(int(row['pos']))
        data=source.read(int(row['size']))
    result=[]
    cursor=0
    while cursor<len(data):
        size=int.from_bytes(data[cursor:cursor+4],'big')
        assert size>0
        result.append(data[cursor+4]&31)
        cursor+=size+4
    assert cursor==len(data)
    return result

def packet_diff(before,changed,after):
    spec,old=samples(before)
    assert spec['time_base']=='1/60000'
    middle=verify_part(changed,FIRST,LAST-FIRST,spec)
    whole=verify_part(after,0,FRAMES,spec)
    def row(x):return tuple(x[k] for k in ('pts','dts','duration','size','flags','data_hash'))
    def index(rows,shift=0):
        return {int(e['pts'])//1000+shift:row(e) for e in rows}
    src=index(old);dst=index(whole)
    outer=[k for k in range(FRAMES)if not FIRST<=k<LAST]
    assert all(src[k]==dst[k] for k in outer),'A picture changed outside the selected bars'
    for i,clip in enumerate(middle):
        expected=row(clip)
        actual=row(whole[i+FIRST])
        assert expected[2:]==actual[2:]
        assert all(int(actual[j])==int(expected[j])+FIRST*1000 for j in (0,1))
    sa,aa=samples(before,'a:0')
    sb,ab=samples(after,'a:0')
    assert sa==sb and [row(e)for e in aa]==[row(e)for e in ab],'changed original audio'
    keys={}
    for k in (0,FIRST,SECOND,LAST,2544,2602):
        sample=whole[k]
        assert int(sample['pts'])==k*1000 and 'K'in sample['flags'],k
        units=nals(after,sample)
        assert 5 in units,k
        keys[str(k)]=units
    digest=lambda rows:hashlib.sha256(''.join(i['data_hash'] for i in rows).encode('ascii')).hexdigest()
    return dict(video_codec=spec,unchanged_video_samples=len(outer),new_video_samples=len(middle),
        unchanged_AAC_packets=len(aa),AAC_digest=digest(ab),closed_IDR_nal_types=keys,
        original_sha256=checksum(before),sha256=checksum(after))

def assemble(cut,insert):
    prior=A/cut.target.name
    head=C/(cut.name+'.head.mp4')
    tail=C/(cut.name+'.tail.mp4')
    manifest=C/(cut.name+'.silk.ffconcat')
    spec,old=samples(prior)
    assert len(old)==FRAMES
    output=['-map','0:v:0','-an','-c:v','copy','-video_track_timescale','60000',
        '-use_editlist','1','-avoid_negative_ts','disabled']
    run(['-i',prior,*output,'-frames:v',str(FIRST),head])
    run(['-ss',f'{LAST/FPS:.8f}','-i',prior,*output,tail])
    for part,first,stop in [(head,0,FIRST),(insert,FIRST,LAST),(tail,LAST,FRAMES)]:
        verify_part(part,first,stop-first,spec)
    script='ffconcat version 1.0\n'+''.join(
        f"file '{path.name}'\nduration {size/FPS:.9f}\n"
        for path,size in ((head,FIRST),(insert,LAST-FIRST),(tail,FRAMES-LAST)))
    manifest.write_text(script,'utf-8')
    run(['-f','concat','-safe','1','-auto_convert','0','-i',manifest,'-i',prior,
        '-map','0:v:0','-map','1:a:0','-c','copy','-map_metadata','1','-map_chapters','-1',
        '-metadata:s:v:0','handler_name=Sylloom','-metadata:s:a:0','handler_name=Designed by KV',
        '-video_track_timescale','60000','-use_editlist','1','-avoid_negative_ts','disabled',
        '-movflags','+faststart+write_colr',cut.partial])
    validate(cut,cut.partial)
    return packet_diff(prior,insert,cut.partial)

def selection_check(digests):
    from camera import Photo,cv2,np
    from reprise import place_words,packet
    from strand import endpoints
    choice=read(C/'silk.choice.json')
    assert set(choice)==set(digests)
    changed=[int(q)for q in digests if digests[q]!=choice[q]]
    assert set(changed)<=set(range(29,37))|set(range(86,94)),changed
    before=Photo(1920,'final',finish=False)
    after=Photo(1920,'final',finish=True)
    tested=[]
    for q in changed:
        guard.budget(P,10)
        a=before.shoot(FIRST+q)
        b=after.shoot(FIRST+q)
        assert before.digests[q]==choice[str(q)]
        assert after.digests[q]==digests[str(q)]
        diff=np.any(a!=b,axis=2).astype(np.uint8)
        l,t,w,h=cv2.boundingRect(diff)
        n=int(np.sum(diff))
        p=endpoints(place_words(q),packet(q)[1])[1]
        assert n<=180 and w<=30 and h<=14,(q,n,w,h)
        assert p[0]-5<=l and l+w<=p[0]+23 and p[1]-7<=t and t+h<=p[1]+7,(q,p,l,t,w,h)
        tested.append(dict(offset=q,first=FIRST+q,second=SECOND+q,pixels=n,box=[l,t,l+w,t+h]))
    report=dict(selected_phases=len(choice),matched_before_finish=len(choice),
        bit_exact_after_finish=len(choice)-len(tested),seam_only=tested,
        purpose='Close the one-pixel sliver at the tilted right edge of l. No pose or timing adjustment.')
    emit(P/'proof'/'silk-selection.json',report)
    note(CUTS['final'],'selected motion checked',positions=len(choice),seams=len(tested),
        peak_changed_pixels=max((r['pixels']for r in tested),default=0))
    return report

def edition(cut,remux_only=False):
    from delivery import verify
    started=date()
    start=time.monotonic()
    key=cut.name+'-silk'
    body=Bars(key,FIRST,LAST,cut.width,cut.quality,cut.speed)
    if not remux_only:render(body)
    prior=read(C/(body.name+'.job.json'))
    assert prior['sha256']==checksum(body.target)
    assert prior['files']==source_summary(),'source changed, regenerate the insert'
    digests=read(C/(body.name+'.loop.json'))
    assert len(digests)==SECOND-FIRST and prior['identical_phases']==SECOND-FIRST
    if cut.name=='final':
        selection_check(digests)
    note(cut,'assembling',inputs='A head, fresh B bars, A ending, full A audio')
    checks=assemble(cut,body.target)
    note(cut,'matched',unchanged=checks['unchanged_video_samples'],audio=checks['unchanged_AAC_packets'])
    record=dict(name=cut.name,start=started,first_frame=cut.start,
        stop_frame=cut.stop,size=[cut.width,cut.height],files=source_summary())
    cut.partial.replace(cut.target)
    try:
        report=verify(cut)
        original=read(A/'proof'/(cut.name+'-verification.json'))
        assert report['sound']==original['sound'],'audio verification changed'
        assert report['logo']==original['logo']
        assert report['picture']['lock']==original['picture']['lock']
        assert report['poster']==original['poster']
        assert report['sha256']==checks['sha256']
        assert report['picture']['replay']['phases']==SECOND-FIRST
        assert report['picture']['replay']['mean_luma_difference']<.35
    except BaseException:
        shutil.copyfile(A/cut.target.name,cut.target)
        if cut.name=='final':shutil.copyfile(A/'poster.jpg',P/'poster.jpg')
        raise
    seconds=time.monotonic()-start
    record.update(finish=date(),run_seconds=round(seconds,2),bytes=cut.target.stat().st_size,
        sha256=checks['sha256'],identical_phases=len(digests),sample_verification=checks)
    if cut.name=='final':record['selected_frames_confirmed']=len(digests)
    emit(C/(cut.name+'.loop.json'),digests)
    emit(C/(cut.name+'.job.json'),record)
    emit(P/'proof'/(cut.name+'-conform.json'),checks)
    note(cut,'approved',sha=record['sha256'],bytes=record['bytes'],seconds=record['run_seconds'])
    return checks

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--cut',choices=['preview','final','both'],default='both')
    args.add_argument('--remux-only',action='store_true',help='Use existing validated inserts if identical')
    args.add_argument('--check',action='store_true',help='Recheck the current approved revision')
    flags=args.parse_args()
    print(assets(),flush=True)
    for k in ('preview','final'):
        if flags.cut not in (k,'both'):continue
        cut=CUTS[k]
        if flags.check:
            from delivery import verify
            diff=packet_diff(A/cut.target.name,C/(k+'-silk.mp4'),cut.target)
            assert diff==read(P/'proof'/(k+'-conform.json'))
            if k=='final':selection_check(read(C/'final-silk.loop.json'))
            verify(cut)
        else:edition(cut,flags.remux_only)
    print(assets(),flush=True)
