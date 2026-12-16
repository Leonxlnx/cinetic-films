"""Shape and timing study at the point where a caret first excites the music."""
from bloom import CELLS,PEAKS,measure
from proofs import *
import opening

choices=[False,opening.Lift(302.,.43,147.,283.),opening.Lift(300.75,.53,206.,298.),
              opening.Lift(300.4,.31,224.,262.)]
stops=[304,308,312,316]

def motion(lift):
    ticks=np.arange(301.,338.,1./16)
    levels=np.asarray([measure(f,lift) for f in ticks])
    total=np.sum(levels,axis=(1,2))
    changes=np.diff(levels,axis=0)
    retreat=np.minimum(changes,0.).sum(axis=0)
    speeds=changes*16.
    i,j,k=np.unravel_index(abs(speeds).argmax(),speeds.shape)
    receipt=dict(model=lift,retreat=float(np.min(retreat)),
        problem_columns=int(np.count_nonzero(np.min(retreat,axis=1)<-1.)),
        fastest_tip=float(speeds[i,j,k]),f=float(ticks[i]),x=float(CELLS[j]),
        initial_percent=float(total[0]/total[-1]*100.),
        final_percent=float(total[-1]/(201.*np.sum(PEAKS))*100.),
        coverage=[round(float(total[(f-301)*16]/total[-1]*100.),2) for f in stops])
    return receipt, np.vstack([ticks, total, np.append(speeds.max(axis=(1,2)),0.),
                             np.append(speeds.min(axis=(1,2)),0.)])

def compare(tag):
    crops=[]
    whole=[]
    sets=[]
    tables=[]
    for lift in choices:
        receipt,chart=motion(lift)
        tables.append(chart)
        sets.append(receipt)
        print(receipt)
        if lift:
            assert receipt['retreat']>-.001
            assert receipt['initial_percent']<.1
            assert receipt['final_percent']>99.99
    np.savez_compressed('test/'+tag+'.npz',profiles=np.stack(tables))
    exportjson('test/'+tag+'.json',sets)
    c=Canvas(W)
    a=Spectrum(c)
    saved=opening.LIFT
    try:
        for lift in choices:
            opening.LIFT=lift
            for f in stops:
                guard.budget(ROOT,10)
                c.start(f)
                opening.request(c,a,f)
                img=c.image()
                # Track the departing tip relative to the moving caret.
                xx=min(round(opening.catch(f))+95,1701)
                crops.append(img.crop((xx-209,399,xx+209,704)))
                whole.append(img.resize((354,199),Image.Resampling.LANCZOS))
        make_grid(crops,4).save('proof/'+tag+'-native.png',compress_level=2)
        make_grid(whole,4).save('proof/'+tag+'-screen.jpg',quality=97,subsampling=0)
        c.gpu()
    finally:
        opening.LIFT=saved
        c.release()

if __name__=='__main__':compare(sys.argv[1])
