"""Summarize verified Aperture outputs without absolute production paths.

Run after the native master, poster and independent .blend checks. This
report pulls its findings from the corresponding signed files. It does not
replace the full logs, source comparisons and editorial review.
"""
from pathlib import Path
import math,sys,hashlib,time,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
from render import signature,utc
from assemble import require

R=P/'proofs'
Q=R/'aperture'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def fingerprint(s):
    f=P/s
    return dict(bytes=f.stat().st_size,sha256=signature(f))
def summary():
    guard.budget(P,10)
    outputs=['final.mp4','poster.jpg','aperture.blend','aperture-notes.md','credits.md',
             'cues.json','matches.json','strips.json']
    files={f:fingerprint(f) for f in outputs}
    movie=files['final.mp4']
    project=files['aperture.blend']
    poster=read(R/'poster-source'/'poster.json')
    verification=read(Q/'verification.json')
    reopening=read(R/'linked-final'/'reopen.json')
    archive=read(R/'aperture-archive.json')
    optic=read(R/'check-D'/'optical-checks.json')
    quality=read(Q/'quality'/'check.json')
    repeat=read(Q/'recapture'/'checks.json')
    music=read(Q/'pulse.json')
    pixels=read(Q/'gauges.json')
    for item in (poster,music):
        require(item['movie_sha256'],movie['sha256'],'movie relationship')
    for item in (verification,quality,pixels):
        require(item['sha256'],movie['sha256'],'movie')
    for item in (archive,reopening):
        require(item['sha256'],project['sha256'],'Blender file')
    require(archive['scan'],[],'resource path review')
    require(reopening['default_scene'],'Aperture','opening scene')
    require([r['frames'] for r in reopening['scenes']],[96,655],'animation scope')
    require(reopening['plan_sha256'],signature(P/'source'/'photography.json'),'photography')
    require(poster['frame'],2399,'chosen poster')
    require(files['poster.jpg']['sha256'],poster['sha256'],'poster')
    require(verification['decode']['count'],2700,'decoded frame count')
    require(verification['contacts']['sha256'],files['matches.json']['sha256'],'contact checks')
    require(repeat['mismatches'],[],'earlier signed frames')
    picks=read(P/'strips.json')
    require(poster['points'],picks,'review coordinates')
    require(len(picks),12,'review count')
    require(picks,sorted(picks),'review order')
    for f,x,y in picks:
        if not (0<=f<2700 and 0<=x<1920 and 0<=y<1080):raise ValueError((f,x,y))
    cues=read(P/'cues.json')
    rows=read(P/'matches.json')
    for table in (cues,rows):
        index=[m['frame'] for m in table]
        require(index,sorted(set(index)),'cue frames')
        for d in table:
            if not d['action'] or not 0<=d['frame']<2700:raise ValueError(d)
    if not {x['frame'] for x in rows}.issubset({x['frame'] for x in cues}):
        raise ValueError('Unrepresented contact in cue list')
    v,a=verification['streams']['streams']
    levels=verification['program']['levels']
    decode=verification['decode']
    result=dict(title='Aperture',utc=utc(),files=files,
          movie=dict(frames=decode['count'],seconds=float(v['duration']),
                     rate=v['avg_frame_rate'],size=[v['width'],v['height']],
                     codec=v['codec_name'],profile=v['profile'],field_order=v['field_order'],
                     aspect=v['sample_aspect_ratio'],pixel_format=v['pix_fmt'],
                     transfer=v['color_transfer'],color=v['color_space'],primaries=v['color_primaries'],
                     range=v['color_range'],packets_checked=verification['video_packets_checked'],
                     decoded_yuv_sha256=decode['decoded_sha256'],fast_start=True,
                     exactly_repeated_frames=decode['identical_to_previous'],
                     uniform_frames=decode['nearly_uniform']),
          sound=dict(codec=a['codec_name'],profile=a['profile'],sample_rate=int(a['sample_rate']),
                     channels=a['channel_layout'],samples=int(a['duration_ts']),
                     integrated_lufs=levels['input_i'],true_peak_dbtp=levels['input_tp'],
                     independent_bar_count=len(music['score']),
                     bar_offsets_ms=[r['delay_ms'] for r in music['score']],
                     shutter_attacks=music['shutter'],**verification['contacts']),
          poster_frame=poster['frame'],thumbnail_frame=687,pick_count=len(picks),cue_count=len(cues),
          native_project=dict(version=reopening['version'],build=reopening['build'],
                  opening=reopening['default_scene'],scenes=reopening['scenes'],
                  shared_meshes=reopening['shared_meshes'],resources=reopening['resources'],
                  autoexec_disabled=reopening['scripts_disabled'],offline=reopening['offline'],
                  factory=reopening['factory'],native_still_count=len(reopening['stills'])),
          picture_checks=dict(signed_frames_recaptured=repeat['count'],
                  h264_frames_sampled=quality['count'],h264_after_conversion=quality['summary'],
                  selected_pixels=pixels['summary'],optics=optic))
    raw=json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False)
    for token in ('C:\\','D:\\',str(P),str(P.parents[1])):
        if token.lower() in raw.lower():raise ValueError('Use only relative public file references')
    (Q/'receipt.json').write_text(raw+'\n',encoding='utf-8')
    print('Release files')
    for name,row in files.items():print(name,row['bytes'],row['sha256'])
    print('Poster',poster['frame'],'Cues',len(cues),'Review points',picks)
    print(result['movie'])
    print('Recording checks',result['sound']['evidence'])
    print('Independent contacts',result['sound']['shutter_attacks'])
    print('Project',result['native_project'])
if __name__=='__main__':summary()
