"""Audio-only proof at delivery rate. The film is never rendered here."""
from cuecheck import *
def verify_audio(preset,raw=False,final=False):
    produce(preset,final,True,True,raw)
    folder=H if final else CACHE/('desk-'+preset)
    primary=folder/'mix.wav'
    sidecar=audition_aac(primary)
    y=decode(sidecar)
    stats=describe(y[:CLIP])
    print('DECODED',stats,flush=True)
    save(folder/'encoded-stats.json',stats)
    report=ffstats(sidecar)
    (folder/'ebu.txt').write_text(report,'utf8')
    cases(folder,'small-'+preset)
    p=oversampled(y[:CLIP],True)
    p0,_=sf.read(primary,dtype='float32')
    r=oversampled(p0,True)
    h=int(np.ceil(len(p)/F60))
    table=[]
    for i in range(h):
        c=slice(i*F60,(i+1)*F60)
        table.append([i,round(db(peak(r[c])),3),round(db(peak(p[c])),3)])
    table=sorted(table,key=lambda q:-q[2])
    save(folder/'peak-table.json',table)
    print('peak positions',table[:7],flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--preset',default='b')
    a.add_argument('--rebuild',action='store_true')
    a.add_argument('--master',action='store_true')
    x=a.parse_args()
    verify_audio(x.preset,x.rebuild,x.master)
