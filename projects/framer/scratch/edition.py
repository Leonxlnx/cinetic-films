"""Self-contained short proof. Render, mux, verify and freeze each new cut."""
from pathlib import Path
import sys,time,shutil,json
from argparse import ArgumentParser
project=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project))
from film import *
from score import Mix
from proof import board,decode
import hashlib
def sha(file):
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def assess(file,start,end):
    seq=decode(file,352)
    print(len(seq),'frames')
    if len(seq)!=end-start:raise ValueError((len(seq),start,end))
    folder=file.with_suffix('')
    folder.mkdir(exist_ok=True)
    mask=np.s_[3:-3,3:-3]
    delta=[float(np.mean(cv.absdiff(a[mask],b[mask]))) for a,b in zip(seq,seq[1:])]
    dark=[round(float(np.mean(a.max(axis=2)<19)),6) for a in seq]
    record={'change':delta,'dark':dark,'strongest':[int(i+1) for i in np.argsort(delta)[-8:]],'darkest':[int(i) for i in np.argsort(dark)[-8:]]}
    print(record['strongest'],record['darkest'],max(dark),flush=True)
    (folder/'motion.json').write_text(json.dumps(record),encoding='utf-8')
    moments=[0,24,53,75,105,183,225,249,293,336,376,422,441,461,476,493,524,538,571,594,632,668,707,746,798,857,904,940,961,973,990,1007]
    sections=[('press',[0,8,16,24,31,37,43,48,53,56,59,64,69,72,76,80,85,89,99,107,117,127,136,152],6,240),
              ('typing',range(153,277,5),5,272),('tools',range(277,434,6),5,272),
              ('family',range(428,558,4),5,264),('select',range(565,744,6),5,272),
              ('update',range(744,943,6),5,272),('feed',range(938,1008,2),5,252),
              ('spread',range(1008,1512,14),6,252)]
    if end>1512:sections.extend([('finish',range(1512,end,24),6,252),
        ('channel',range(1758,1895,5),5,288),('stem',range(1895,1943,2),4,344),
        ('water',range(1938,2030,3),5,288),('dry',range(2026,2088,4),4,320),('page',range(2088,2358,6),5,288),('tail',range(2352,end,7),5,288)])
    for name,ids,n,width in [('board',moments,4,352),*sections]:
        picks=[i-start for i in ids if start<=i<end]
        if picks:encode(folder/(name+'.jpg'),board(seq,picks,n,width))
def main(stem,width,quality,start,end):
    silent=S/(stem+'-quiet.mp4')
    final=S/(stem+'.mp4')
    restore=S/('variant-'+stem)
    restore.mkdir(exist_ok=True)
    records={}
    for file in sorted(project.iterdir()):
        if file.suffix not in ['.py','.vert','.frag','.glsl']:continue
        records[file.name]=sha(file)
        frozen=restore/file.name
        if frozen.exists():
            if frozen.read_bytes()!=file.read_bytes():raise ValueError('Changed source '+file.name)
        else:shutil.copyfile(file,frozen)
    if not silent.exists():
        stage=Movie(width,quality)
        stage.film(silent,start,end)
        stage.close()
    if not final.exists():
        s=Mix((end-start)/FPS,start/FPS)
        s.studio();s.valley()
        if hasattr(s,'gather'):s.gather()
        s.bake(silent,final)
    assess(final,start,end)
    (restore/'manifest.json').write_text(json.dumps(dict(files=records,result=sha(final),start=start,end=end,width=width,quality=quality),indent=2),encoding='utf-8')
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('stem')
    a.add_argument('-w',type=int,default=640)
    a.add_argument('-q',type=int,default=0)
    a.add_argument('-s',type=int,default=0)
    a.add_argument('-e',type=int,default=1512)
    args=a.parse_args()
    main(args.stem,args.w,args.q,args.s,args.e)
