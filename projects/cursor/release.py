"""Tie the exact finished file to its read windows, audio contacts and credits.

This does not replace the strict decode and chapter checks in build.py.
Use 'python release.py preview' or 'python release.py master' against an
already verified full cut. Running without arguments only checks the plan.
"""
from common import *
from media import require,digest,command
import collections,math
from pathlib import Path

def script():
    import plan,foley
    draft=load('edit.json')
    require(draft==plan.EDITS,'stale edit plan')
    check=json.loads(command([sys.executable,'-B',ROOT/'cinetic-studio/scripts/review.py',
                              '--plan',P/'edit.json','--fps','60','--seconds','45']))
    save('proofs/script-check.json',check)
    declared=load('cues.json')
    require(declared==foley.cues(),'stale cues')
    for key in ('frame','action'):
        values=[x[key] for x in declared]
        if key=='frame':
            require(values==sorted(set(values)),'cue timing')
        else:
            require(all(v.strip() for v in values),'empty cue')
    phrases=[t for t in draft if 'line' in t]
    by_frame={t['frame']:t for t in check['script']['lines']}
    hits=collections.Counter()
    links=[]
    for t in phrases:
        a,b=t['readable'],t['read_until']
        require(0<=a<b<=2700,(a,b))
        row=by_frame[t['frame']]
        require((a,b,t['line'])==(row['first'],row['until'],row['line']),row)
        hits.update(range(a,b))
        links.append(dict(line=t['line'],in_frame=a,out_exclusive=b,
                 audio_contacts=[s['frame'] for s in declared if a<=s['frame']<b]))
    require(draft[-1]['kind']=='brand' and draft[-1]['read_until']==2700,'missing signature')
    summary=dict(clauses=len(phrases),words=sum(x['words'] for x in by_frame.values()),
        occupied_positions=len(hits),uninterrupted_seconds_per_clause_minimum=round(min(
           (t['read_until']-t['readable'])/60 for t in phrases),4),
        peak_simultaneous_clauses=max(hits.values()),review_questions=check['questions'],
        lines=links)
    return summary

def review(name):
    import picture,decode
    chart=script()
    recipe=picture.RECIPES[name]
    require(recipe.length==2700,name)
    def get(label):return load(recipe.folder/(label+'.json'))
    checked=get('verified')
    joined=get('assembly')
    tables=get('sample-tables')
    decoded=get('decoded')
    mix=get('audio')
    media=digest(recipe.target)
    poster=digest('poster.jpg' if name=='master' else Path('proofs')/name/'poster.jpg')
    require(checked['file']==decoded['file']==joined['checksum']==media,'file changed')
    require(checked['poster']==decoded['poster'] and checked['poster']['jpeg']==poster,'poster changed')
    require(decode.POSTER==checked['poster']['frame'],'poster frame')
    require(checked['checkout']['basis']==picture.basis() and joined['key']==recipe.key,
            'rendering sources changed')
    require(checked['checkout']['score']==mix['encoded']==digest(picture.AUDIO),'score changed')
    require(checked['strict_decode'] and decoded['decoded_frames']==2700,'strict decode')
    require((recipe.folder/'decode.log').stat().st_size==0,'decode warnings')
    hold=checked['hold']
    require(hold['first']==load('edit.json')[-1]['readable'] and hold['count']==2700-hold['first'],
            'different signature read')
    require(joined['mux']['unbroken_source_holds'][-1]==[hold['first'],2700],'signature moved')
    require(checked['fps']==60 and checked['seconds']==45.,'duration')
    video,sound=[tables['tracks'][k] for k in ('vide','soun')]
    require(video['size']==checked['image']==[recipe.width,recipe.height],'resolution')
    require(checked['nclx']==video['nclx']==[1,1,1,0] and checked['faststart'],'header mismatch')
    require(video['packets']==2700 and sound['packets']==mix['aac_packets'],'packet count')
    require(sound['edit']['start']==mix['priming_samples'],'priming')
    require(mix['program_samples']==2160000 and mix['same_aac_packets'],'score integrity')
    require(all(j['chapter_matches'] and j['seek_matches'] for j in decoded['joins']),'seek evidence')
    require([j['frame'] for j in decoded['joins']]==list(recipe.bounds[:-1]),'join list')
    require(joined['mux']['metadata']['comment'].replace('\r\n','\n')==picture.metadata(),'credits changed')
    require(checked['title']==joined['mux']['metadata']['title']==picture.TITLE,'title')
    public=read('credits.md')
    require(public.startswith('# '+picture.TITLE) and 'mixkit.co' not in public,'check references')
    require('June 2026' in public and '/cursor-is-now-grok-build/179623' in public,'historical note')
    actions=load('cues.json')
    direct=mix['direct']
    if name=='master':require(direct==load('matches.json'),'direct output changed')
    require([dict(frame=x['frame'],action=x['action']) for x in direct]==actions,'cue mismatch')
    require([x['frame'] for x in mix['phase_pcm']]==[x['frame'] for x in actions],'phase list')
    for x in direct:
        require(x['evidence'] in ('match','weak','ambiguous'),x)
        require(math.isfinite(x['delay_ms']) and 0<=abs(x['correlation'])<=1.,x)
    supplement=dict(max_abs_shift_samples=max(abs(x['shift_samples']) for x in mix['phase_pcm']),
                    compared_positions=len(mix['phase_pcm']))
    docs=['edit.json','details.json','cues.json','credits.md','public.txt','README.md']
    if name=='master':docs.append('matches.json')
    notice=dict(as_of=now(),title=picture.TITLE,stage=name,movie=media,poster=poster,
        poster_frame=decode.POSTER,metadata_matches_public_text=True,
        accompanying_files=[digest(p) for p in docs],picture_source_hash=picture.basis(),
        timescale=tables['movie_timebase'],duration_ticks=tables['movie_duration'],
        image=checked['image'],frames=2700,fps=60,bt709_nclx=video['nclx'],vui=checked['vui'],
        raw_joins_verified=[x['frame'] for x in decoded['joins']],sync_positions=len(video['sync']),
        stationary_signature=hold,bit_rate_aac=mix['bit_rate'],presented_samples=mix['program_samples'],
        stereo=mix['stereo'],mono=mix['mono'],cue_matches=mix['summary'],
        worst_direct_delay_ms=max(abs(x['delay_ms']) for x in direct),
        direct_questions=checked['direct_questions'],independent_pcm_lags=supplement,editorial=chart)
    if name=='master':
        control=get('music-control')
        weak=next(v for v in direct if v['frame']==793)
        require(weak==control['original_measurement'],'music control comparison')
        require(not control['fx_overlap'],'control touches a recorded effect')
        separate=control['release_residual_vs_control_difference']
        geom=load('proofs/clearance.json')
        notice['supplemental_music_passage']=dict(
             event=793,scope=control['description'],control_levels=control['central_rms_dbfs'],
             passage_check=separate,direct_measurement_unchanged=True)
        notice['minimum_word_gaps']=[(q['sequence'],q['smallest_gap_in_pixels'])
                                    for q in geom['type']['sequences']]
        notice['incoming_line_clearance']=geom['on_roll']['least']
        require('editorial cutaway' in public and 'editorial cutaway' in picture.metadata(),
                'Check documentation of the editorial cutaway.')
        require(checked['height']==decoded['height'],'height evidence')
        notice['height']=checked['height']
        if joined.get('prior_edition'):
            compare=get('inheritance')
            require(compare['approved']==joined['prior_edition']['movie'],'earlier edition mismatch')
            require(compare['revised']==media and compare['unchanged_video_packets']==2460 and
                    compare['audio_packets_identical'] and compare['poster_identical'],'check earlier evidence')
            notice['inheritance']=compare
        notice['review_strips']=decoded['boards']
        require(all((Path('proofs')/name/f).is_file() for f in decoded['boards']),'review strips')
    save(recipe.folder/'handoff.json',notice)
    return {k:v for k,v in notice.items() if k not in ('accompanying_files','editorial')}

if __name__=='__main__':
    args=sys.argv[1:]
    if args:
        if len(args)!=1 or args[0] not in ('preview','master'):raise ValueError(args)
        result=review(args[0])
    else:
        result=script()
        del result['lines']
    print(json.dumps(result,ensure_ascii=False,indent=2))
