"""Final board and miniatures for an existing, independently checked master."""
import sys
import reels as r
def inspect(name):
    import contacts,readout,glance,downbeat,tremor,sources
    sources.verify(r.D/'sources.json')
    report=r.read(r.D/'out/masters'/f'{name}.json')
    receipt=r.read(r.D/'prev'/f'{name}-review/picture.json')
    if report['sha256']!=receipt['sha256']:raise RuntimeError('Picture audit is out of date.')
    if (r.D/'prev'/f'{name}.mp4').exists():raise RuntimeError('Preview and master names collide.')
    contacts.clicks(name)
    contacts.passages(name)
    phone=readout.read(name)
    reading=glance.check(name,320)
    if not all(q['order_confirmed'] for q in reading['views'].values()):
        print('Review the order of the miniature labels.',flush=True)
    tremor.inspect(name)
    if report['score'].get('local'):return
    entries=downbeat.board(name)
    for act,m in entries.items():
        e=m['evidence']
        print(act,e['evidence'],e['correlation'],e['delay_ms'],flush=True)
if __name__=='__main__':inspect(sys.argv[1])

