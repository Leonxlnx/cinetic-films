"""Assemble the local verification package from the checked, full-res edition."""
import sys
import json
import hashlib
from pathlib import Path
import subprocess as sp
from collections import Counter
import itertools
from fractions import Fraction
import shutil
import struct
from argparse import ArgumentParser

P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent))
import master
from master import load,hash_file
S=P/'scratch'

def table(p,stream):
    fields='packet=pts,dts,duration,flags,size,data_hash:stream=time_base,codec_name,start_time,duration_ts,sample_rate,channels,nb_frames,bit_rate'
    doc=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams',stream+':0','-show_packets',
        '-show_streams','-show_entries',fields,'-show_data_hash','SHA256','-of','json',str(p)]))
    samples=doc['packets']
    record=doc['streams'][0]
    assert len(samples)==int(record['nb_frames'])
    assert int(record['duration_ts'])*Fraction(record['time_base'])==Fraction(2688,60)
    assert float(record['start_time'])==0.
    return samples,record

def boxes(p):
    size=p.stat().st_size
    with p.open('rb') as f:
        out={}
        while f.tell()<size:
            pos=f.tell()
            n,s=struct.unpack('>I4s',f.read(8))
            if n==1:n=struct.unpack('>Q',f.read(8))[0]
            if n==0:n=size-pos
            if n<8 or n>size-pos:raise IOError('Invalid MP4 box')
            out[s.decode('ascii')]=[pos,n]
            f.seek(pos+n)
    return out

def h264(path,source,sections):
    raw=boxes(path)
    assert raw['moov'][0]<raw['mdat'][0]
    v,vstream=table(path,'v')
    orig,info=table(source,'v')
    assert len(v)==len(orig)==2688
    assert Fraction(vstream['time_base'])==Fraction(1,60000)
    assert vstream['time_base']==info['time_base']
    assert [r['pts'] for r in sorted(v,key=lambda row:row['pts'])]==[i*1000 for i in range(len(v))]
    assert all(r['duration']==1000 and r['dts']==(i-2)*1000 for i,r in enumerate(v))
    assert all(r['pts']>=r['dts'] for r in v)
    keyframes=sorted(r['pts']//1000 for r in v if 'K' in r['flags'])
    assert all(s['first'] in keyframes for s in sections)
    assert all(r[k]==q[k] for r,q in zip(v,orig) for k in ('pts','flags','size','data_hash'))
    return {'container_boxes':raw,'faststart':True,'video_bit_rate':int(vstream['bit_rate']),
        'video_time_base':vstream['time_base'],'pts_step_ticks':1000,'dts_step_ticks':1000,
        'decode_lead_ticks':2000,'exact_payloads_compared_to_picture_mp4':len(v),
        'timeline_and_payload_hash':master.identity([[r['pts'],r['dts'],r['flags'],r['size'],r['data_hash']] for r in v])}

def aac(path,source):
    a,astr=table(path,'a')
    b,proof=table(source,'a')
    assert astr['codec_name']=='aac' and int(astr['sample_rate'])==48000 and int(astr['channels'])==2
    assert Fraction(astr['time_base'])==Fraction(1,48000)
    assert len(a)==len(b)
    assert all(x[k]==y[k] for x,y in zip(a,b) for k in ('pts','dts','duration','flags','size','data_hash'))
    assert all(r['pts']==r['dts'] for r in a)
    assert all(v['pts']+v['duration']==u['pts'] for v,u in zip(a,a[1:]))
    assert a[-1]['pts']+a[-1]['duration']==2150400
    return {'audio_bit_rate':int(astr['bit_rate']),'packet_count':len(a),'time_base':astr['time_base'],
            'first_pts':a[0]['pts'],'program_last_sample_exclusive':2150400,
            'exact_payloads_compared_to_approved_F':len(a),
            'timeline_and_payload_hash':master.identity([[r['pts'],r['duration'],r['size'],r['data_hash']] for r in a])}

def repeated(exact):
    holds=[(637,701,'Read the first question'),(754,766,'Hold 7 by 7 before ruling'),
           (817,820,'Ruling complete, before the table tilts'),
           (1342,1396,'Read the second question'),(2138,2186,'I see it'),
           (2304,2313,'Length lands in the answer'),(2314,2335,'Read answer with caret'),
           (2336,2376,'Read answer after blink'),(2531,2687,'Title and music tail')]
    runs=[]
    for _,g in itertools.groupby(enumerate(exact),lambda x:x[1]-x[0]):
        run=list(g)
        lo=run[0][1]-1;hi=run[-1][1]
        roles=[label for start,stop,label in holds if start<=lo<=hi<=stop]
        runs.append([lo,hi,roles[0] if roles else 'inspect'])
    return runs

def audio_detail(folder):
    document=load(folder/'audio-measurements.json')
    contacts=load(folder/'contacts.json')
    active=contacts['contacts']
    assert contacts['sha256']==document['sha256']
    assert len(active)==len(document['measurements'])==176
    summary={k:document[k] for k in ('stereo','mono','sample_rate','decoded_samples','program_samples','left_right_correlation')}
    assert -15.<=summary['stereo']['LUFS']<=-14. and summary['stereo']['dBTP']<=-1.2
    assert summary['sample_rate']==48000 and summary['decoded_samples']==summary['program_samples']==2150400
    def delay(rows):
        return {'observed':len(rows),'evidence':dict(Counter(r['evidence'] for r in rows)),
            'zero_delay_count':sum(r['delay_samples']==0 for r in rows),
            'maximum_absolute_delay_samples':max(abs(r['delay_samples']) for r in rows),
            'minimum_correlation':min(r['correlation'] for r in rows)}
    full=document['measurements']
    strong=[r for r in full if r['evidence']=='match']
    errors=[{'frame':r['frame'],'action':r['action'],'delay_ms':r['delay_ms'],'correlation':r['correlation']}
            for r in strong if abs(r['delay_samples'])>48]
    direct={
        'overall':delay(full),
        'above_threshold':delay(strong),
        'above_threshold_beyond_one_ms':errors,
        'repeat_series':delay(contacts['unsubtracted_groups']),
        'program_clock':delay(document['clock']),
        'music':delay(document['music'])}
    bands=[q['residual']['in_band'] for q in active]
    raw=[q['residual'] for q in active]
    findings={
        'full_bandwidth':delay(raw),'source_eq':delay(bands),
        'assumption':'The exact gain envelope, simultaneous effects and music are known. These are supporting observations using the mixer. Keep them separate from direct waveform matches.'}
    onsets=[q for q in active if q.get('picture')]
    point=[q for q in active if q['family']=='ui']
    assert len(onsets)>80 and len(point)==64
    report={
        'direct':direct,
        'model_assisted':findings,
        'matched_picture_contacts':len(onsets),
        'range_from_independent_picture_to_dry_peak_ms':[
            min(q['picture']['peak_delta_ms'] for q in onsets),
            max(q['picture']['peak_delta_ms'] for q in onsets)],
        'page':contacts['page_events'],
        'recorded_interface_sounds':len(point),
        'dry_peak_from_ui_marker_ms':contacts['summary']['ui']['peak_ms'],
        'dry_onset_minus_18dB_from_ui_marker_ms':contacts['summary']['ui']['first_18dB_ms'],
        'events_by_family':contacts['counts'],
        'pitch_comparison':contacts['bar']}
    return summary,report

def stage(path,target):
    digest=hash_file(path)
    if target.exists():
        if hash_file(target)!=digest:raise ValueError(f'Another {target.name} already exists.')
        return digest
    temp=target.with_name('temp-'+master.uuid.uuid4().hex)
    shutil.copyfile(path,temp)
    if hash_file(temp)!=digest:raise ValueError('Different hash after copy.')
    temp.rename(target)
    return digest

def release(edition='theorem-master',publish=False):
    d=master.destination(edition)
    path=d.with_suffix('.mp4')
    receipt=load(d/'receipt.json')
    config=load(d/'plan.json')
    approved=load(S/'theorem-f/receipt.json')
    sha=hash_file(path)
    if sha!=receipt['master_sha256']:raise ValueError('Changed final movie.')
    assert config['picture_source']==approved['picture_source']==receipt['picture_source']
    assert receipt['audio']==approved['audio']
    master.verify_plan(d,config)
    if master.project_record(P)!=config['hashes']:raise ValueError('Changed source.')
    q=S/(edition+'-proof')
    dec=load(q/'picture/decoded.json')
    ctl=load(q/'controls/absolute.json')
    assert all(t['master_sha256']==sha for t in (dec,ctl))
    assert dec['decoded_frames']==2688 and dec['dimensions']==[1920,1080]
    assert dec['video']['each_section_random_access']
    assert not ctl['inherited_sections']
    geometry=load(q/'geometry.json')
    registration=load(q/'registration.json')
    assert geometry['overlaps']==0 and geometry['uncovered_area']==25
    assert registration['registered_edge']['maximum_5_centre_error']<.01
    turns=repeated(dec['rgb_duplicates'])
    missed=[r for r in turns if r[2]=='inspect']
    if missed:print('Please inspect',missed,flush=True)
    master.guard.budget(P)
    parts=S/(edition+'-parts')
    mix=load(parts/'parts.json')
    for item in mix['parts']:
        assert hash_file(parts/item['file'])==item['sha256']
    assert mix['pcm_sha256']==receipt['audio']['sha256']
    assert mix['measured_maximum_difference']<1.e-6
    stereo,marks=audio_detail(q/'audio')
    assert load(q/'audio/audio-measurements.json')['sha256']==sha
    packet=h264(path,d/'picture.mp4',receipt['sections'])
    sounds=aac(path,S/'theorem-f.mp4')
    stereo.update(sounds)
    samples=[v for r in receipt['sections'] for v in r['samples']]
    assert len(samples)==2688 and sum(samples)==36467 and max(samples)==124
    record={'final':'final.mp4','sha256':sha,'bytes':path.stat().st_size,
        'source_edition':str(d.relative_to(P).as_posix()),'source_receipt_sha256':hash_file(d/'receipt.json'),
        'source_plan_sha256':hash_file(d/'plan.json'),'picture_inputs':config['picture_source'],
        'audio_pcm_sha256':receipt['audio']['sha256'],'approved_study_mix':approved['master_sha256'],
        'poster_sha256':hash_file(P/'poster.jpg'),'gallery_still':86,
        'video':dec['video'],'dimensions':dec['dimensions'],'frames':dec['decoded_frames'],
        'packets':packet,'sampling':{'temporal_samples':sum(samples),'range':[min(samples),max(samples)],
                'registration':'Absolute-time at 60 fps, centered 46.7 percent shutter','surface':'8 samples per pixel'},
        'repeated_rgb':dec['rgb_duplicates'],'identical_runs_inclusive':turns,
        'rgb_tests':{k:v for k,v in dec['compression'].items() if k!='by_frame'},
        'joins':{k:v for k,v in ctl.items() if k!='measurements'},
        'cues_sha256':hash_file(d/'sound/cues.json'),'matches_sha256':hash_file(q/'audio/matches.json'),
        'contacts_sha256':hash_file(q/'audio/contacts.json'),
        'audio':stereo,'cue_validation':marks,
        'mix_parts':{'count':len(mix['parts']),'sha256':hash_file(parts/'parts.json'),
              'maximum_sum_error':mix['measured_maximum_difference']},
        'geometry':{k:geometry[k] for k in ('samples','interior_tests','overlaps','outer_area','piece_area','copies',
          'uncovered_area','first_white_areas','last_white_polygon','last_squared_distances')},
        'proof_folder':q.relative_to(P).as_posix(),
        'proofs':{v:hash_file(q/v) for v in ('audio/audio-measurements.json','audio/matches.json','audio/contacts.json',
            'controls/absolute.json','picture/decoded.json','picture/frames.json','geometry.json','registration.json')}}
    print(json.dumps({k:v for k,v in record.items() if k not in ('proofs','repeated_rgb','geometry')},indent=2))
    if publish:
        if missed:raise ValueError('Inspect unclassified repeated pictures.')
        master.guard.budget(P)
        stage(path,P/'final.mp4')
        stage(d/'sound/cues.json',P/'cues.json')
        stage(q/'audio/matches.json',P/'matches.json')
        stage(q/'audio/contacts.json',P/'contacts.json')
        target=P/'verification.json'
        if target.exists():
            if load(target)!=record:raise ValueError('Different verification report.')
        else:master.save(target,record)
        print('Local handoff ready',hash_file(P/'final.mp4'),flush=True)
    return record

if __name__=='__main__':
    args=ArgumentParser()
    args.add_argument('--local-copy',action='store_true')
    info=args.parse_args()
    release(publish=info.local_copy)
