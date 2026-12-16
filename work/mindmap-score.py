from pathlib import Path
import collections,json,hashlib
work=Path(__file__).resolve().parent
sub=work.parent/'projects/mindmap'
proof=sub/'cache/master'
def read(p):return json.loads(p.read_bytes())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
raw=read(sub/'cues.json')
mix=read(proof/'recorded-print.json')
expected='775bcd8d0bacf66954f5418286e5d96c50ba5ac3b735ff9034918d7ed2fe7a0d'
assert sha(sub/'final.mp4')==expected
primary=read(proof/'matches.json')
assert len(primary)==len(raw['cues'])==75
assert mix['summary']['exact_sum'] and len(mix['contacts'])==len(raw['recorded_effects'])==8
def key(a):return a['frame'],a['action']
assert collections.Counter(map(key,raw['cues']))==collections.Counter(map(key,primary))
out=[{k:v[k] for k in ('frame','action','delay_ms','correlation','evidence')} for v in primary]
for actual,layer in zip(mix['contacts'],raw['recorded_effects']):
    assert [layer[k] for k in ('action','gesture','sample')]==[actual[k] for k in ('action','gesture','sample')]
    assert layer['frame']==round(actual['sample']/800)
    assert actual['evidence']=='clear' and actual['correlation']>.92 and actual['delay_ms']==0
    out.append(dict(frame=layer['frame'],action=f"Pointer {layer['gesture']} · {layer['action']}",delay_ms=actual['delay_ms'],correlation=actual['correlation'],evidence='match'))
out=sorted(out,key=lambda item:item['frame'])
(work/'mindmap-timeline.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print('Recorded and synthesized cues',len(out),collections.Counter(x['evidence'] for x in out))

