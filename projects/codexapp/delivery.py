"""Tie the independent local delivery files to their encode, decode and music receipts."""
from media import *
from decimal import Decimal
import argparse
def ledger():
    rows=(H/'WORK.md').read_text('utf-8-sig').splitlines()
    active=Decimal('0')
    before=None
    for line in rows:
        if not re.match(r'^\|\s*\d\d:\d\d:',line):continue
        row=[s.strip()for s in line.strip('|').split('|')]
        if len(row)<3:raise ValueError(line)
        try:value=Decimal(row[-1])
        except Exception as e:raise ValueError(line) from e
        if before is None and active+value>=Decimal('240'):
            before=row[0]
        active+=value
    return {'minutes':str(active),'first_240_interval':before}
def indexed(p):return {'path':here(p),'bytes':p.stat().st_size,'sha256':sign(p)}
def inspect_delivery(target):
    final=target=='final'
    room()
    pre=load(V/(target+'-receipt.json'))
    post=load(V/(target+'-inspection.json'))
    audio=load(H/('decoded-'+target+'.json'))
    files=[H/(target+'.mp4'),H/'credits.md',H/'public.txt',H/'README.md',
           H/'cues.json',H/'edit.json',H/'details.json',H/'levels.json',H/'sound.json',
           H/('decoded-'+target+'.json'),V/(target+'-receipt.json'),V/(target+'-inspection.json'),
           V/(target+'-contact.jpg'),V/(target+'-narrative.jpg'),V/(target+'-details.jpg'),
           V/(target+'-gestures.jpg'),V/(target+'-read.jpg'),CACHE/'aac-trial.m4a']
    if final:files+=[H/'poster.jpg',H/'matches.json']
    data=[indexed(p)for p in files]
    movie=data[0]
    assert movie['sha256']==pre['clock']['sha256']==post['sha256']==audio['sha256']
    assert target==pre['target']
    assert pre['gl_buffer_bytes']<=180000000
    assert pre['digest']==digest(pre['source'])
    for item,expected in pre['source'].items():
        if sign(H/item)!=expected:raise RuntimeError('Changed input '+item)
    print('source',len(pre['source']),'files, digest',pre['digest'],flush=True)
    clock=pre['clock']['checks']
    assert clock['video.duration']==clock['audio.duration']=='45'
    assert clock['video.nb_frames']=='2700'
    assert post['signal']['count']==2700 and not post['signal']['black']
    assert post['worst_mean_channel_delta']<4.
    for f,still in post['still'].items():
        assert still['sha256']==sign(H/still['source']),f
    if final:assert post['still']['45']['source']=='poster.jpg'
    board=load(H/'edit.json')
    assert all(0<=a['frame']<b['frame']<2700 for a,b in zip(board,board[1:]))
    for r in board:
        if 'line' in r:assert 0<=r['frame']<=r['readable']<r['read_until']<=2700
    for f,x,y in load(H/'details.json'):
        assert 0<=f<2700 and 0<=x<1920 and 0<=y<1080
    assert validate_stems()['stems']==pre['stems']
    links=load(H/'cues.json')
    rows=audio['events']
    key=lambda r:(r['frame'],r['action'])
    assert list(map(key,links))==list(map(key,rows))
    if final:
        matches=load(H/'matches.json')
        assert list(map(key,links))==list(map(key,matches))
        for a,b in zip(matches,rows):assert all(v==b[k]for k,v in a.items())
    direct=sum(r['evidence']=='match'for r in rows)
    max_delay=max(abs(r['delay_ms'])for r in rows)
    metrics=audio['audio']
    assert -15.<=metrics['loudness']<=-14. and metrics['true_peak']<=-1.2
    recipe=ledger()
    assert recipe['first_240_interval']
    check=dict(target=target,source_digest=pre['digest'],files=data,stamp=stamp(),creative_record=recipe,
               design_clock='60 fps',positions=2700,start=pre['start'],encode_complete=pre['encode_complete'],
               device=pre['device'],gl_bytes=pre['gl_buffer_bytes'],elapsed=pre['elapsed'],colors=[
                   clock['video.color_primaries'],clock['video.color_transfer'],clock['video.color_space']],
               peak=metrics['true_peak'],loudness=metrics['loudness'],contacts=len(links),direct=direct,
               maximum_absolute_cue_delay_ms=max_delay,sample_error=post['worst_mean_channel_delta'])
    if final:
        proof=load(V/'preview-receipt.json')
        a,b=pre['source'],proof['source']
        check['changes_from_preview']=sorted(k for k in set(a)|set(b) if a.get(k)!=b.get(k))
    save(V/(target+'-delivery.json'),check)
    print(movie)
    print('measured',check['loudness'],check['peak'],'direct',direct,'of',len(links),'greatest arrival offset',max_delay,flush=True)
    if final:print('poster',data[-2],'changed vs preview',check['changes_from_preview'],flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('stage',choices=('preview','final','ledger'))
    x=a.parse_args()
    if x.stage=='ledger':print(ledger())
    else:inspect_delivery(x.stage)
