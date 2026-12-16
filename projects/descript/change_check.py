"""Prove the boundaries of the retitle against the first approved native."""
from render import *
from dataclasses import replace
from itertools import groupby
import verify

ARCHIVE=ROOT/'earlier'

def report(where,name):
    return json.loads((where/'proof'/('native-'+name+'.json')).read_text('utf-8'))

def differences(left,right):
    assert len(left)==len(right)==LENGTH
    changed=[i for i,(l,r) in enumerate(zip(left,right)) if l!=r]
    groups=[]
    for _,g in groupby(enumerate(changed),lambda q:q[1]-q[0]):
        ids=[f for _,f in g]
        groups.append([ids[0],ids[-1]+1])
    return groups

def packets(job):
    v,a,keys=verify.packets(job)
    video=[]
    stream=hashlib.sha256()
    with job.output.open('rb') as f:
        for i,k in enumerate(v+a):
            f.seek(int(k['pos']))
            raw=f.read(int(k['size']))
            if i<len(v):video.append(hashlib.sha256(raw).digest())
            else:stream.update(raw)
    clock=[(q['pts'],q['dts'],q['size'],q['duration']) for q in a]
    return stream.hexdigest(),clock,video,keys

def review():
    earlier=report(ARCHIVE,'production')
    current=report(ROOT,'production')
    assert current['mix']==earlier['mix']==digest(MIX)
    assert digest(ROOT/'poster.jpg')==digest(ARCHIVE/'poster.jpg')
    assert digest(ROOT/'public.txt')==digest(ARCHIVE/'public.txt')
    assert digest(ARCHIVE/'final.mp4')==earlier['sha256']
    assert digest(ROOT/'final.mp4')==current['sha256']
    def raster(p):return [k for r in p['chapters'] for k in r['source_crc32']]
    pictures=differences(raster(earlier),raster(current))
    assert pictures and all(a>=918 and b<=1001 for a,b in pictures),pictures
    decoded=differences(report(ARCHIVE,'cadence')['crc'],report(ROOT,'cadence')['crc'])
    job=JOBS['native']
    base=replace(job,output=ARCHIVE/'final.mp4')
    au0,clock0,vid0,keys0=packets(base)
    au1,clock1,vid1,keys1=packets(job)
    assert au0==au1 and clock0==clock1 and keys0==keys1
    compressed=differences(vid0,vid1)
    assert all(777<=l<r<=1083 for l,r in decoded+compressed)
    cues=json.loads((ROOT/'cues.json').read_text('utf-8'))
    matches=json.loads((ROOT/'matches.json').read_text('utf-8'))
    assert cues==[dict(frame=p['frame'],action=p['action']) for p in matches]
    print('Changed source, encoded and decoded intervals',pictures,compressed,decoded,flush=True)
    data=dict(earlier=earlier['sha256'],selected=current['sha256'],mix=current['mix'],
              audio_packets=len(clock1),audio_payload_sha256=au1,
              identical_audio_payloads_and_clocks=True,identical_keyframes=True,
              identical_poster=True,source_changes=pictures,compressed_changes=compressed,
              decoded_changes=decoded,comparison='Frame ranges start inclusive and end exclusive.',
              direct_cues=len(cues),exchange_cues=[p for p in matches if 918<=p['frame']<1001])
    dump(PROOF/'change-check.json',data)
    print(au1,data['exchange_cues'],flush=True)
    return data

PICKS=[
    (946,504,540),(949,531,470),(951,474,434),(952,470,455),
    (953,1476,689),(955,1384,733),(957,1362,564),(960,484,404),
    (964,466,404),(964,948,540),(966,1436,686),(969,669,415),
    (970,1250,264),(973,579,700),(975,571,584),(977,1238,428),
    (979,1238,513),(981,1238,540),(985,621,540),(990,1238,540)]
def lenses():
    from press import cv2,layer,label,INK,CREAM,dataimg,pixels
    job=JOBS['native']
    w,h=414,220
    cols=4
    board,c=layer((w+7)*cols+7,(h+37)*(len(PICKS)//cols)+7,INK)
    frames=sorted(set(f for f,x,y in PICKS))
    start=frames[0]
    sel='+'.join(f'eq(n,{f-start})' for f in frames)
    args=verify.decode_cmd(job,start)+['-map','0:v:0','-frames:v',str(len(frames)),
        '-vf',f"select='{sel}',scale=iw:ih:in_color_matrix=bt709:in_range=limited:out_range=full:flags=spline+accurate_rnd+full_chroma_int",
        '-fps_mode','passthrough','-pix_fmt','bgra','-threads:v','1','-f','rawvideo','pipe:1']
    proc=sp.Popen(args,stdout=sp.PIPE)
    for f in frames:
        got=proc.stdout.read(job.width*job.height*4)
        shot=np.frombuffer(got,dtype='uint8').reshape((job.height,job.width,4))
        for i,(key,x,y) in enumerate(PICKS):
            if f!=key:continue
            u,v=x-w//2,y-h//2
            left,top=7+i%cols*(w+7),7+i//cols*(h+37)
            region=shot[v:v+h,u:u+w]
            c.drawImage(dataimg(region),left,top)
            label(c,f'{f:04d}     {x}, {y}',left+6,top+h+15,16,CREAM)
    assert not proc.stdout.read(1) and proc.wait()==0
    assert cv2.imwrite(str(PROOF/'native-exchange.png'),pixels(board.makeImageSnapshot())[:,:,:3])

if __name__=='__main__':
    review()
    if 'inspect' not in sys.argv:lenses()

