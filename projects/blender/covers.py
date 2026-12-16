"""Choose a real frame on the release raster and save a high-quality JPEG.

The JPG receives exactly the decoded frame, with its normal BT.709 video to
full-range RGB conversion. No re-lighting, crop, added artwork or enlargement.
"""
from pathlib import Path
import math,sys,os,json,argparse,subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
from render import entry,info,signature
import studycut
from PIL import Image,ImageCms
import direction as D
D.load()
from material import color_pick,color_pointer
from animation import iris_pointer
from curve_editor import key_xy
FRAMES=(43,463,517,640,657,687,881,1247,1583,1664,1948,1978,
        2080,2180,2329,2363,2399,2437,2466,2516)
def integer(p):return [int(round(float(t))) for t in p]
def strip_points():
    positions=[
        (43,848.,522.),             # title and factory workspace
        (239,577.,240.),            # eighth Array rib
        (472,806.,538.),            # front cell in topology
        (508,775.,511.),            # diaphragm assembly
        (657,1107.,807.),           # pie into the first material hit
        (852,*color_pointer(852,852.,color_pick(852))),
        (1065,1192.,71.+189.*2.56), # connection to Normal
        (1577,*iris_pointer(1577.)),
        (1686,*key_xy(80.-8.*D.soft(1686,1663,1693))),
        (1966,1154.,561.),          # exact optical registration
        (2078,942.,448.),           # focus on the engraved letter A
        (2613,960.,540.)]           # shutter on the center
    return [integer(v) for v in positions]

def board(movie,label,save=False):
    section=entry(label)+'-covers'
    studycut.study(movie,section,list(FRAMES),width=456,cols=4,stills=save)
    return P/'proofs'/section

def poster(frame,replace=False,reel=None):
    out=P/'proofs'/entry(reel) if reel else P
    movie=out/'cut.mp4' if reel else P/'final.mp4'
    dest=entry(reel)+'/poster-source' if reel else 'poster-source'
    if not 0<=frame<2700:raise ValueError(frame)
    stream=info(movie)
    if (stream['width'],stream['height'],stream['nb_frames'])!=(1920,1080,'2700'):
        raise ValueError(stream)
    jpg=out/'poster.jpg'
    if jpg.exists() and not replace:raise FileExistsError(jpg)
    # Seek to an exact whole second. studycut chooses the remaining frame
    # inside the decoded presentation sequence, never a nearby key frame.
    studycut.study(movie,dest,[frame],width=640,cols=1,stills=True)
    still=P/'proofs'/dest/f'{frame:04d}.png'
    rgb=Image.open(still)
    if rgb.size!=(1920,1080) or rgb.mode!='RGB':raise ValueError(rgb)
    temp=P/'proofs'/dest/'pending.jpg'
    rgb.save(temp,quality=97,subsampling=0,optimize=True)
    with Image.open(temp) as check:
        check.load()
        if check.size!=rgb.size or check.mode!=rgb.mode:raise ValueError(check)
    os.replace(temp,jpg)
    record=dict(frame=frame,seconds=round(frame/60,6),width=1920,height=1080,
                movie_sha256=signature(movie),decoded_png_sha256=signature(still),
                sha256=signature(jpg),bytes=jpg.stat().st_size,points=strip_points())
    (P/'proofs'/dest/'poster.json').write_text(json.dumps(record,indent=2))
    (out/'strips.json').write_text(json.dumps(record['points'],indent=2))
    print(jpg.name,frame,record['bytes'],'bytes',record['sha256'])
    return record

if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('--frame',type=int)
    q.add_argument('--trial')
    q.add_argument('--replace',action='store_true')
    q.add_argument('--reel',help='Read and store poster alongside a separate native rebuild')
    ns=q.parse_args()
    guard.budget(P,10)
    if ns.trial:
        trial=entry(ns.trial)
        board('proofs/'+trial+'/cut.mp4',trial)
    elif ns.frame is not None:poster(ns.frame,ns.replace,ns.reel)
    else:board('final.mp4','master',True)

