"""Inspect all decoded native frames, all timestamps and the actual AAC mix."""
from master import *
import verify_audio,edition,registration
REVIEWER=ROOT.parent.parent/'cinetic-studio'/'scripts'/'review.py'
OUT=ROOT/'review'
def checksums(path):
    # Decode YUV without conversion. Compare hashes of neighboring full frames.
    command=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(path),'-map','0:v:0','-an','-fps_mode','passthrough','-pix_fmt','yuv420p','-threads','1','-f','framecrc','-']
    lines=sp.check_output(command).decode('utf-8')
    (OUT/'frames.crc').write_text(lines,encoding='utf-8')
    rows=[[s.strip() for s in r.split(',')] for r in lines.splitlines() if r and not r.startswith('#')]
    assert len(rows)==PLAY,len(rows)
    assert all(int(r[4])==1920*1080*3//2 for r in rows)
    dups=[i for i in range(1,len(rows)) if rows[i-1][5]==rows[i][5]]
    return {'native_frames':len(rows),'neighboring_exact_repeats':dups}
def inspect(path,quick=False):
    guard.budget(ROOT,10)
    path=ROOT/path
    assert path.is_file()
    OUT.mkdir(exist_ok=True,parents=True)
    stream=validate_stream(path,PLAY,True)
    with path.open('rb') as fp:
        head=fp.read(1<<20)
        assert b'moov' in head and (b'mdat' not in head or head.index(b'moov')<head.index(b'mdat'))
    edition.record()
    synced=verify_audio.examine(path,True,listen=not quick)
    fps=checksums(path)
    print(fps,flush=True)
    registration_result=None if quick else registration.report(path)
    args=[sys.executable,str(REVIEWER),str(path),'--fps','60','--size','1920x1080','--seconds','45','--out',str(OUT),'--max-peak','-1.2','--web','--strict-cadence','--edit',str(ROOT/'edit.json'),'--cues',str(ROOT/'matches.json')]
    if quick:args+=['--width','192','--radius','2']
    else:
        args+=['--auto','--html','--radius','6','--width','304']
        for point in edition.inspect_points():args+=['--detail']+[str(value) for value in point]
    output=OUT/'report.json'
    prior=output.stat().st_mtime_ns if output.exists() else None
    outcome=sp.run(args,stdout=sp.PIPE,stderr=sp.STDOUT)
    (OUT/'screening.log').write_bytes(outcome.stdout)
    if not output.exists() or output.stat().st_mtime_ns==prior:
        print(outcome.stdout.decode('utf-8','replace')[-1300:],flush=True)
        raise RuntimeError('No review report')
    report=json.loads(output.read_text('utf-8'))
    audio=report['audio']
    issues=list(report['errors'])
    if audio['integrated_lufs'] is None or not -15<=audio['integrated_lufs']<=-14:issues.append('Program loudness outside the intended range.')
    if audio['true_peak_dbtp'] is None or audio['true_peak_dbtp']>-1.2:issues.append('Decoded peak above the intended ceiling.')
    if fps['neighboring_exact_repeats']:issues.append('Inspect exact neighboring decoded repeats.')
    if outcome.returncode:issues.append('Reviewer reported issues.')
    verified=[d for d in synced if d['evidence']=='match']
    uncertain=[d for d in synced if d['evidence']!='match']
    sync_info={'raw_contacts':len(synced),'matches':len(verified),'uncertain':uncertain,'max_abs_delay_ms_verified':max([abs(d['delay_ms']) for d in verified] or [None])}
    v=stream['streams'][0]
    keep=('codec_name','profile','level','width','height','sample_aspect_ratio','pix_fmt','field_order','r_frame_rate','avg_frame_rate',
          'color_primaries','color_transfer','color_space','color_range','chroma_location','time_base','duration_ts','duration','bit_rate')
    video={key:v[key] for key in keep}
    video['moov_before_mdat']=True
    manifest={'verified_utc':now(),'file':path.name,'sha256':sha(path),'bytes':path.stat().st_size,
              'poster':POSTER,'poster_sha256':sha(ROOT/'poster.jpg') if (ROOT/'poster.jpg').is_file() else None,
              'poster_bytes':(ROOT/'poster.jpg').stat().st_size if (ROOT/'poster.jpg').is_file() else None,
              'video':video,'cadence':fps,'audio':audio,'source_matching':sync_info,
              'features':report['edit']['features'],'editor_label_frames':report['edit']['frames_by_kind'],
              'details':edition.inspect_points(),'issues':issues}
    if registration_result:
        manifest['decoded_bell_delta_px']=registration_result['decoded_pixel_measurement']['separation_px']
        manifest['paired_relative_offset_px']=registration_result['paired_view']['live_minus_plate_relative_px']
    (ROOT/'verification.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(manifest,ensure_ascii=False,indent=1),flush=True)
    if issues:raise RuntimeError('Inspect the local report.')
if __name__=='__main__':inspect(sys.argv[1] if len(sys.argv)>1 else 'final.mp4')

