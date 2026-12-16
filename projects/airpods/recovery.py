"""Production preflight without a full render.

Use already encoded proofs to exercise an awkward four-way assembly, including
the two non-integer-millisecond boundaries. Verify the absolute-time renderer
on a representative status-light frame and record the actual production hash.
"""
from masterplan import *
def preflight():
    dest=ROOT/'recovery'
    dest.mkdir(exist_ok=True,parents=True)
    identity,files=inputs()
    print('Locked versions',len(files),identity['hash'],flush=True)
    save(dest/'identity.json',identity)
    # Production checkpoints are picture-only. The short proofs already
    # contain AAC, whose priming timestamps would bias a concat test.
    def picture(file):
        clip=dest/file.name
        subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-threads','2','-i',str(file),
                        '-map','0:v:0','-an','-c:v','copy',str(clip)],check=True)
        return clip
    d=picture(ROOT/'audit-d'/'detent.mp4')
    p=picture(ROOT/'lens-e'/'through-port.mp4')
    items=[(d,23),(p,174),(d,23),(d,23)]
    for file,n in items:verify_video(info(file)[0],n)
    path=dest/'joints.mp4'
    result=assembly(dest/'joints.txt',items,path,243)
    verify_video(info(path)[0],243)
    print(result,flush=True)
    save(dest/'clock.json',result)
    assert missing([])==(0,124)
    chunks=[dict(first=x,stop=y) for _,x,y in CHAPTERS]
    assert missing(chunks)==(2646,2646)
    assert missing(chunks[:2]+chunks[3:])==(431,677)
    chunks[1]['stop']=375
    assert missing(chunks)==(375,431)
    from render import Film,Image,np
    lens=Film(960,4)
    for k in (2326,2342,2404,2542):
        budget(ROOT)
        a=lens.frame(k/60.)
        Image.fromarray(np.ascontiguousarray(a)).save(dest/f'f{k}.png',compress_level=2)
    print('Preflight complete',flush=True)
if __name__=='__main__':preflight()
