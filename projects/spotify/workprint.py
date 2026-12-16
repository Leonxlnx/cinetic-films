"""Make a complete 60 Hz sound workprint and matching cutting-room boards."""
from render import *
from strips import sheet
import picture,listening
def board(prefix):
    s=[29,100,132,156,171,209,244,253,261,283,293,294,299,321,353,404,420,436,451,481,509,515,534,564,607,616,641,695,743,752,783,803,844,872,891,923,964,1012,1032,1041,1054,1068,1069,1089,1118,1125,1166,1183,1215,1232,1254,1294,1347,1418,1434,1478]
    sheet(picture.scene,s[:28],prefix+'-1',4,400)
    sheet(picture.scene,s[28:],prefix+'-2',4,400)
    s=[1575,1631,1774,1857,1913,1938,1978,2025,2068,2110,2139,2159,2194,2221,2243,2254,2272,2284,2296,2303,2315,2398,2476,2589]
    sheet(picture.scene,s,prefix+'-3',4,400)
def profile(prefix):
    timing=[]
    for frame in [84,244,313,422,542,789,933,1116,1320,1543,1698,1829,1862,1881,1985,2055,2226,2316,2416,2506,2592]:
        guard.budget(H,10)
        t0=time.perf_counter();cpu=time.process_time()
        c,buf=new_canvas(1920,1080)
        picture.scene(c,float(frame))
        wall=time.perf_counter()-t0
        rec=dict(frame=frame,wall_ms=round(wall*1000),cpu_ms=round((time.process_time()-cpu)*1000),min_a=int(buf[:,:,3].min()))
        print(rec,flush=True)
        timing.append(rec)
    (H/'review'/f'{prefix}-timing.json').write_text(json.dumps(timing,indent=2))
if __name__=='__main__':
    prefix=sys.argv[1]
    guard.budget(H)
    board(prefix)
    profile(prefix)
    if '--board' not in sys.argv:
        track=H/'review/mix-preview.wav'
        b=Budget(704,'rush',0)
        out=H/'review'/f'{prefix}.mp4'
        render('film',out,b,0,2700,track)
        m=listening.compare(out,0,H/'review'/f'{prefix}-contact.json')
        print('dry matches',sum(x['evidence']=='match' for x in m),'/',len(m))
        print('AAC',listening.loud(listening.read_audio(out)))
