"""Production renderer with shot-bounded checks and opt-in pickup ranges.

Every invocation uses the complete model, shader, score and typography hash.
A pickup version can reuse byte-identical shots from an earlier version only
when explicitly named and when geometry, fonts, bakes, music drivers and
recorded soundtrack are unchanged. Ranges expand to complete affected shots.
"""
from masterplan import *
def changes(old,new):
    return sorted(key for key in old.keys()|new.keys() if old.get(key)!=new.get(key))
def verify(chunks):
    for q in chunks:
        budget(ROOT)
        p=part_path(q)
        if p.stat().st_size!=q['bytes'] or file_hash(p)!=q['sha256']:
            raise ValueError(f'Checkpoint differs from its receipt: {p}')
        if q['stop']>chapter_at(q['first'])[2]:raise ValueError(q)
def begin_cut(a,stage,lock,files):
    record=dict(name=a.name,render=lock,reason=a.reason,chunks=[],runs=[])
    if a.previous:
        if not a.range or not a.reason:raise ValueError('Specify --range FIRST STOP and --reason for a pickup.')
        old=json.loads((PATH/valid(a.previous)/'state.json').read_text('utf8'))
        if not old.get('output') or missing(old['chunks'])[0]!=LENGTH:raise ValueError('Use a completed source version.')
        for key in ('assets','settings','schedule'):
            if old['render'][key]!=lock[key]:raise ValueError('Full render required for changed '+key)
        if any(not (0<=x<y<=LENGTH) for x,y in a.range):raise ValueError(a.range)
        requested=[(title,x,y) for title,x,y in CHAPTERS if any(first<y and stop>x for first,stop in a.range)]
        affected=[x[0] for x in requested]
        keep=[x for x in old['chunks'] if x['chapter'] not in affected]
        verify(keep)
        record.update(previous=a.previous,changed=changes(old['render']['code'],lock['code']),
                      requested=a.range,pickups=requested,chunks=keep)
    elif a.range:
        raise ValueError('Specify --previous before requesting pickup ranges.')
    version(files,stage/'source.zip')
    record['archive']=file_hash(stage/'source.zip')
    return record

def main(a):
    started=time.monotonic()
    if not 60<=a.seconds<=1440:raise ValueError('Set a production slot between 60 and 1440 seconds.')
    name=valid(a.name)
    stage=PATH/name
    stage.mkdir(exist_ok=True,parents=True)
    file=ROOT/(name+'.mp4')
    notes=stage/'state.json'
    lock,files=inputs()
    if notes.exists():
        record=json.loads(notes.read_text('utf8'))
        if record['render']!=lock:
            raise ValueError('This production source has changed. Choose a new --name for changed inputs.')
        if record['archive']!=file_hash(stage/'source.zip'):raise ValueError('Unexpected archive hash.')
        if a.previous and record.get('previous')!=a.previous:raise ValueError('Inconsistent pickup version.')
        if a.range and record.get('requested')!=a.range:raise ValueError('Inconsistent requested range.')
        verify(record['chunks'])
    else:
        if file.exists():raise FileExistsError(file)
        record=begin_cut(a,stage,lock,files)
        save(notes,record)
    if record.get('output'):
        if file_hash(file)!=record['output']['sha256']:raise ValueError('Output digest differs from its receipt.')
        print('Already verified',name,record['output'],flush=True)
        return
    first,stop=missing(record['chunks'])
    run=dict(first=first,limit=a.seconds,source=lock['hash'])
    record['runs'].append(run)
    save(notes,record)
    camera=None
    while first<LENGTH:
        budget(ROOT)
        if time.monotonic()-started>a.seconds-28:break
        if camera is None:
            from render import Film,render
            camera=Film(1920,4)
        shot=chapter_at(first)[0]
        path=stage/f'shot-{first:05d}.mp4'
        options=argparse.Namespace(out=str(path),first=first,stop=stop,crf=14,temporal=7,
                stride=1,sound=None,until=started+a.seconds-12)
        tick=time.monotonic()
        print('Rendering',shot,first,stop,report(ROOT),flush=True)
        complete=render(camera,options)
        streams=info(path)
        assert len(streams)==1
        verify_video(streams[0],complete-first)
        if inputs()[0]!=lock:raise ValueError('Source edits during exposure. This checkpoint was not committed.')
        elapsed=time.monotonic()-tick
        q=dict(file=path.name,owner=name,source=lock['hash'],chapter=shot,first=first,stop=complete,
               seconds=round(elapsed,3),fps=round((complete-first)/elapsed,3),
               bytes=path.stat().st_size,sha256=file_hash(path))
        record['chunks'].append(q)
        record['chunks'].sort(key=lambda s:s['first'])
        run.update(stop=complete,seconds=round(time.monotonic()-started,3))
        first,stop=missing(record['chunks'])
        record['next']=first
        save(notes,record)
        print('Committed',shot,q['first'],complete,q['fps'],'fps. Next frame',first,flush=True)
    if first<LENGTH:
        print('Ready to resume',name,first,'with the same command',flush=True)
        return
    verify(record['chunks'])
    entries=[(part_path(q),q['stop']-q['first']) for q in record['chunks']]
    clock=assembly(stage/'concat.txt',entries,file)
    v,sound=info(file)
    verify_video(v,LENGTH)
    assert sound['codec_name']=='aac' and int(sound['sample_rate'])==48000 and sound['channels']==2
    record['output']=dict(video=v,audio=sound,clock=clock,bytes=file.stat().st_size,sha256=file_hash(file))
    run['seconds']=round(time.monotonic()-started,3)
    save(notes,record)
    print('Picture and sound assembled',file,record['output'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',required=True)
    p.add_argument('--seconds',type=int,default=1260)
    p.add_argument('--previous')
    p.add_argument('--range',type=int,nargs=2,action='append',metavar=('FIRST','STOP'))
    p.add_argument('--reason',default='')
    main(p.parse_args())
