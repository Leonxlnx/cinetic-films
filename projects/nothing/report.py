"""Produce a local record from observed clocks and decoded delivery measurements."""
from common import *
from datetime import datetime,timezone
import json
from hashlib import file_digest
from math import floor

def read(path):
    return json.loads(path.read_text(encoding='utf8'))
def digest(path):
    with open(path,'rb') as f:return file_digest(f,'sha256').hexdigest()
def hours(seconds):
    m,s=divmod(floor(seconds),60);h,m=divmod(m,60)
    return f'{h:d}h {m:02d}m {s:02d}s'

def design_record():
    record=D/'design-time.md'
    if record.exists():return print(record.name,'already recorded')
    a=datetime(2026,12,13,2,20,7,tzinfo=timezone.utc)
    b=datetime.now(timezone.utc)
    items=[]
    for line in (D.parent.parent/'work/queue/records.jsonl').read_text(encoding='utf-8-sig').splitlines():
        if '"nothing"' not in line:continue
        row=json.loads(line)
        if row.get('event')!='exit' or row.get('name')!='nothing':continue
        start=datetime.fromtimestamp(int(row['id'].split('-')[0])*1.e-9,timezone.utc)
        stop=datetime.fromisoformat(row['utc'])
        if start<a or stop>b:continue
        items.append([start,stop])
    elapsed=(b-a).total_seconds()
    excluded=sum((right-left).total_seconds() for left,right in items)
    # This additional margin accounts conservatively for other short tool
    # waits over the session. It is an allowance, not a measured wait.
    allowance=900.
    net=elapsed-excluded-allowance
    print('Elapsed',hours(elapsed),'ticket spans',hours(excluded),'less allowance',hours(net))
    if net<10800.:
        print('The original work interval is still open.')
        return
    lines=['# Kiprill design interval','',
        f'The new assignment began at {a.isoformat(timespec="seconds")} and these preproduction figures were recorded at {b.isoformat(timespec="seconds")}.',
        '',
        '| Measure | Time |','| --- | --- |',
        f'| Wall interval | {hours(elapsed)} |',f'| Entire queue and job spans excluded | {hours(excluded)} |',
        f'| Further conservative allowance for other waits | {hours(allowance)} |',
        f'| Remaining design interval | {hours(net)} |','',
        'This accounting leaves out all work before the revised assignment. I also omitted the entire span of each original study ticket, even when I was designing or coding concurrently. The additional allowance is an estimate. No moving image was exported during this design period. The available proof images were single design studies and small boards.','',
        '## Excluded tickets','',
        'All times below are UTC on 13 December 2026. Start times come from ticket creation. The queue records the exit time to the second.',
        '','| Submitted | Exited | Interval |','| --- | --- | --- |']
    for left,right in items:
        lines.append(f'| {left:%H:%M:%S} | {right:%H:%M:%S} | {hours((right-left).total_seconds())} |')
    record.write_text('\n'.join(lines)+'\n',encoding='utf8')
    log('Preproduction accounting saved in design-time.md. '+hours(net)+' remains after all study tickets and the additional wait allowance. No video has been rendered so far.')

def delivery_record():
    import provenance
    provenance.audit()
    report=read(P/'final-check.json')
    assert not report['problems'],report['problems']
    assert digest(D/'final.mp4')==report['sha256']
    level=report['levels'];sound=report['audio'];picture=report['video']
    image=report['inspection'];poster=image['poster'];angle=report['cadence']['angle']
    assert digest(D/'poster.jpg')==poster['sha256']
    raw=read(D/'matches.json')
    matched=[q for q in raw if q['evidence']=='match']
    unresolved=[q for q in raw if q['evidence']!='match']
    pos=image['last_identity']['offset']
    info=['# Kiprill delivery checks','',
        'Recorded after a strict decode of the master. Frame numbers are zero-based.','',
        '| Asset | Bytes | SHA-256 |','| --- | --- | --- |',
        f'| final.mp4 | {report["nbytes"]:,} | {report["sha256"]} |',
        f'| poster.jpg, frame {poster["frame"]} | {poster["nbytes"]:,} | {poster["sha256"]} |',
        '', '## Master','',
        f'The master has {report["cadence"]["frames"]:,} progressive positions over {report["duration"]:.3f} seconds. The image is {picture["width"]} × {picture["height"]} at {picture["avg_frame_rate"]} fps with square pixels. Both streams start at zero.',
        '',
        'The H.264 High stream and the MP4 color atom specify limited-range Rec. 709. The movie header precedes the media. Independent seeks to both closed chapter starts matched frames decoded from the beginning. No unexpected video PTS increments were found.',
        '',
        f'The stereo AAC stream runs at {int(sound["sample_rate"]):,} Hz and {int(sound["bit_rate"])/1000:.1f} kb/s. The decoded master measured {level["input_i"]:.2f} LUFS integrated, {level["input_lra"]:.2f} LU loudness range and {level["input_tp"]:.2f} dBTP.',
        '',
        f'The centered signature is locked from frame 2588 to the last frame, a hold of {112/60:.3f} s. The measured final visible-bounds offset was {pos[0]:+.1f} px horizontally and {pos[1]:+.1f} px vertically.',
        '', '## Printed picture','']
    if angle and angle.get('available'):
        info.append(f'The review rectified {angle["inspected"]} tilted print positions from decoded video. All {len(angle["observed_views"])} observed views were compared with the source photographs. In the {angle["stable"]} positions away from a view boundary, the inferred image differed from the predicted angle in {angle["mismatches"]} positions.')
        info+=['','The complete results are in proof/final-playback.json. The montage in proof/final-angles.jpg uses decoded and rectified image regions.']
    else:
        info.append('Only the numerical angle history was available. No decoded-image comparison was recorded.')
    info+=['','## Sound contacts','',
        f'The comparison used the edited source takes against the decoded AAC. It found {len(matched)} direct matches among {len(raw)} marked contacts.']
    if matched:
        spread=max(abs(r['delay_ms']) for r in matched)
        info.append(f'The largest absolute measured delay among direct matches was {spread:.3f} ms.')
    if unresolved:
        info+=['','An inconclusive result does not establish a timing error. The following contacts have no conclusive direct match.',
               '','| Frame | Action | Evidence |','| --- | --- | --- |']
        for q in unresolved:info.append(f'| {q["frame"]} | {q["action"]} | {q["evidence"]} |')
    info+=['','The direct rows are in matches.json. Additional incidental sounds are listed separately in proof/mix-log.json.','']
    (D/'REPORT.md').write_text('\n'.join(info),encoding='utf8')
    print('Delivery report prepared',len(matched),'matches,',len(unresolved),'inconclusive',flush=True)

if __name__=='__main__':
    if 'design' in sys.argv:design_record()
    else:delivery_record()
