"""Profile isolated poses under the shared queue. Last static check."""
from machine import *
import cProfile,pstats,time
from io import StringIO
from PIL import Image
import film
def timings(rd,f):
    timer=cProfile.Profile(timer=time.process_time)
    a=time.time()
    b=time.process_time()
    timer.enable()
    x=rd.compose(f)
    timer.disable()
    wall=time.time()-a
    cpu=time.process_time()-b
    note=StringIO()
    pstats.Stats(timer,stream=note).strip_dirs().sort_stats('tottime').print_stats(30)
    (P/'ref'/f'cost-{f}.txt').write_text(note.getvalue(),encoding='utf-8')
    print(heartbeat(),f,film.stock(f).taps,'taps','wall',round(wall,4),'cpu',round(cpu,4),flush=True)
    return Image.fromarray(x).convert('RGB')
if __name__=="__main__":
    rd=film.Render(1920,2)
    try:
        # Distinct key poses, assembled as a small static timing board.
        tiles=Image.new('RGB',(3*522,3*294),(36,37,35))
        for i,k in enumerate((24,145,265,497,712,880,1131,1387,2069)):
            im=timings(rd,k)
            tiles.paste(im.resize((522,294),Image.Resampling.LANCZOS),(i%3*522,i//3*294))
            if k in (145,265,1387):im.save('proofs/full-%04d.jpg'%k,quality=98,subsampling=0)
        tiles.save('proofs/intervals.jpg',quality=96,subsampling=0)
        from spot_experiment import proof_spot
        proof_spot(rd.ed)
    finally:
        rd.close()

