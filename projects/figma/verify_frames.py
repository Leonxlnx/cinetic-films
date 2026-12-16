"""Compare native RGB witnesses from each edit with the assembled H.264 frames."""
from argparse import ArgumentParser
import json
from common import *
from segments import digest, fingerprint
from board import frames

# (cx, cy, width, height) in the decoded 1920 x 1080 gate.
# Each paired crop keeps the original on the left and the decode on the right.
DETAILS={
    8:(1203,422,546,380),58:(959,907,620,322),180:(1179,512,568,432),
    722:(1005,538,644,504),821:(1059,505,674,424),844:(975,361,672,542),
    963:(1114,654,654,392),
    1183:(473,480,566,364),1218:(1107,600,566,364),1350:(966,539,580,358),
    1417:(934,613,662,508),1519:(1052,836,664,448),1717:(432,814,662,440),
    2036:(1100,495,690,608),2099:(961,546,560,418),
    2445:(960,829,704,352),2699:(774,353,664,320),
}
Y=np.array([[.2126,.7152,.0722]],np.float32)
def load_frame(path):
    im=cv.imread(str(path),cv.IMREAD_COLOR)
    if im is None or im.shape!=(1080,1920,3):raise ValueError(f'Bad source image at {path}.')
    return cv.cvtColor(im,cv.COLOR_BGR2RGB)

def save(path,image):
    args=[cv.IMWRITE_PNG_COMPRESSION,1] if path.suffix=='.png' else [cv.IMWRITE_JPEG_QUALITY,96]
    if not cv.imwrite(str(path),image[:,:,::-1],args):raise IOError(path)

def compare(source,decoded):
    if source.shape!=decoded.shape:raise ValueError('Different source and decoded image sizes.')
    y1=cv.transform(source,Y)
    y2=cv.transform(decoded,Y)
    d=cv.absdiff(y1,y2)
    bins=np.bincount(d.reshape(-1),minlength=256)
    high=int(np.searchsorted(np.cumsum(bins),.99*d.size))
    mae=cv.mean(cv.absdiff(source,decoded))[:3]
    rms=cv.norm(y1,y2,cv.NORM_L2)/np.sqrt(y1.size)
    stats={
        'mae_rgb':round(float(np.mean(mae)),4),'mae_y':round(cv.mean(d)[0],4),
        'p99_y':high,'psnr_y_db':round(float(20*np.log10(255./rms)),3) if rms>0 else None,
        'bias_y':round(cv.mean(y2)[0]-cv.mean(y1)[0],4),
    }
    small=(480,270)
    return stats,cv.resize(y1,small,interpolation=cv.INTER_AREA),cv.resize(y2,small,interpolation=cv.INTER_AREA)

def movement(i,ref,play,previous):
    if previous is None or previous[0]!=i-1:return None
    _,a,b=previous
    def dist(x,y):return round(cv.mean(cv.absdiff(x,y))[0],4)
    signal=dist(ref,a)
    same=(dist(ref,play)+dist(a,b))*.5
    shifted=(dist(ref,b)+dist(a,play))*.5
    # In a long hold the adjacent frames often differ only by a small
    # amount of grain. Do not assign a temporal alignment to those pairs.
    evidence='low motion' if signal<max(.65,2.0*same) else ('aligned' if shifted>same else 'review')
    return {'reference_motion':signal,'decoded_motion':dist(play,b),
            'same_frame_error':round(same,4),'neighbor_error':round(shifted,4),'evidence':evidence}

def write_crop(i,source,decoded,out):
    x,y,w,h=DETAILS[i]
    region=np.s_[y-h//2:y+h//2,x-w//2:x+w//2]
    a,b=source[region],decoded[region]
    if a.shape!=(h,w,3):raise ValueError(f'The crop at {i} is outside the picture.')
    name=f'pair-{i:04d}.png'
    gap=np.full((h,6,3),34,np.uint8)
    save(out/name,np.concatenate([a,gap,b],axis=1))
    row,_,_=compare(a,b)
    return {'file':name,'center_xy':[x,y],'size':[w,h],**row}

def sheets(sections,thumbs,out):
    # Two frames before and after each internal boundary. The first and
    # last frames of the movie occupy separate bookends of the final row.
    strips=[]
    begin=sections[0]['first']
    for section in sections[1:]:
        f=section['first']
        strips.append((f-2,f-1,f,f+1))
    f=sections[-1]['first']+sections[-1]['frames']
    strips.append((begin,begin+1,f-2,f-1))
    records=[]
    for base in range(0,len(strips),5):
        block=strips[base:base+5]
        table=np.full((len(block)*222+8,4*328+8,3),29,np.uint8)
        for row,indices in enumerate(block):
            for col,i in enumerate(indices):
                x,y=8+328*col,8+222*row
                table[y:y+180,x:x+320]=thumbs[i]
                cv.putText(table,f'{i:04d}',(x+2,y+204),cv.FONT_HERSHEY_SIMPLEX,.57,(231,231,231),1,cv.LINE_AA)
        name='cuts-%02d.jpg'%(1+base//5)
        save(out/name,table)
        records.append({'file':name,'zero_based_frames':block})
    return records

def verify_receipt(folder,video):
    receipt=json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
    if digest(video)!=receipt['master_sha256']:raise ValueError('Master file differs from its receipt.')
    if digest(folder/'picture.mp4')!=receipt['picture_sha256']:raise ValueError('Assembled picture changed.')
    if fingerprint(folder/'frozen-source')!=receipt['settings']['source']:raise ValueError('Frozen renderer changed.')
    if receipt['settings']['width']!=1920 or receipt['settings']['fps']!=60:raise ValueError('Native footage required.')
    cursor=0
    for part in receipt['sections']:
        if part['first']!=cursor or part['frames']<1:raise ValueError('Nonsequential section.')
        if digest(folder/part['file'])!=part['sha256']:raise ValueError('A source section changed.')
        cursor+=part['frames']
    if cursor!=2700:raise ValueError(f'Expected 2700 frames, found {cursor}.')
    return receipt

def process(video,folder,sections,out,extra=(),observe=None):
    out.mkdir(exist_ok=True,parents=True)
    witnesses=folder/'witness'
    files={int(p.stem):p for p in witnesses.glob('*.png')}
    start=sections[0]['first']
    stop=sections[-1]['first']+sections[-1]['frames']
    needed=set()
    for part in sections:
        a=part['first'];b=a+part['frames']
        needed.update((a,a+1,b-2,b-1))
    if not needed<=files.keys():raise ValueError(f'No references for frames {sorted(needed-files.keys())}.')
    all_frames=sorted(k for k in files if start<=k<stop)
    thumbs={}
    results=[]
    previous=None
    requested=sorted(set(all_frames).union(f for f in extra if start<=f<stop))
    for index,img in frames(video,[f-start for f in requested],1920):
        i=index+start
        if observe:observe(i,img)
        if i not in files:continue
        ref=load_frame(files[i])
        stats,a,b=compare(ref,img)
        row={'frame':i,'witness_sha256':digest(files[i]),**stats}
        if i in needed:
            row['at_section_edge']=True
            thumbs[i]=cv.resize(img,(320,180),interpolation=cv.INTER_AREA)
        if i in DETAILS:row['crop']=write_crop(i,ref,img,out)
        pair=movement(i,a,b,previous)
        if pair:row['from_previous']=pair
        previous=(i,a,b)
        results.append(row)
        if len(results)%16==0:print(f'Compared {len(results)} of {len(all_frames)} native frames.',flush=True)
    if [m['frame'] for m in results]!=all_frames:raise ValueError('Missing decoded comparison.')
    transitions=[row['from_previous']['evidence'] for row in results if 'from_previous' in row]
    checks={
        'master_sha256':digest(video),'witness_count':len(results),'section_count':len(sections),
        'boundary_frames_checked':len(needed),'adjacent_frame_pairs':len(transitions),
        'alignment':{kind:transitions.count(kind) for kind in ('aligned','low motion','review')},
        'max_mae_y':max(m['mae_y'] for m in results),'max_mae_rgb':max(m['mae_rgb'] for m in results),
        'max_p99_y':max(m['p99_y'] for m in results),
        'min_psnr_y_db':min((m['psnr_y_db'] for m in results if m['psnr_y_db'] is not None),default=None),
        'max_abs_bias_y':max(abs(m['bias_y']) for m in results),
    }
    notes={
        'method':'RGB source before encoding compared with a Rec. 709 limited-range decode at the same presentation number.',
        'luma':'Full-range integer luma from 0.2126 R + 0.7152 G + 0.0722 B. MAE and percentiles are on a 0 to 255 scale.',
        'movement':'Via 480 x 270 area means. Below 0.65 luma motion or twice the aligned error, adjacent frames are too alike to test order.',
        'crops':'Left is source. Right is decoded. The plate pairs use a one-to-one pixel scale.',
        'review':'Check high-error frames and all low-motion holds visually. Compression can hide small changes.',
    }
    record={'summary':checks,'notes':notes,'strips':sheets(sections,thumbs,out),'samples':results}
    (out/'boundaries.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(checks,indent=2),flush=True)
    return record

if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,help='Chapter job with receipt.json and its reference PNGs')
    parser.add_argument('video',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    receipt=verify_receipt(args.folder,args.video)
    process(args.video,args.folder,receipt['sections'],args.out)
