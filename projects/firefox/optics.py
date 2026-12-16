"""Inspect the actual delivery encode beside the exact 4:2:0 input reels.

This concentration of 1:1 crops catches loss of fine plankton, type, moving
edges and colour in the master. The small view resamples the *whole delivered
frame*, in sRGB code values, to approximate a 360 px wide player.
"""
from master import *
from PIL import ImageDraw,ImageFont
from itertools import chain
SHEETS=(
 ('opening',[
   (0,960,333,'Firefox'),
   (75,1133,630,'Shortcut'),
   (88,1276,630,'Favicon'),
   (164,1316,532,'Question'),
   (269,995,528,'Canals'),
   (375,1045,476,'Picture-in-Picture')]),
 ('sidebar',[
   (444,1318,855,'Player'),
   (563,448,514,'Vertical tabs'),
   (615,652,455,'Row in motion'),
   (679,735,375,'Group'),
   (736,798,341,'Ocean zones'),
   (773,303,587,'Twilight')]),
 ('ruler',[
   (793,567,560,'Ruler'),
   (802,680,626,'Changing depth'),
   (824,817,608,'3,700 m'),
   (901,821,651,'Siphonophore'),
   (953,824,641,'Poralia'),
   (1013,823,379,'French guide')]),
 ('translation',[
   (1128,969,368,'Toolbar'),
   (1253,1113,866,'Translate'),
   (1282,1468,265,'French'),
   (1290,1468,265,'Dither'),
   (1304,1468,265,'English'),
   (1426,776,292,'Back to tab')]),
 ('split',[
   (1495,496,320,'Collapse sidebar'),
   (1620,456,525,'Split View'),
   (1708,1428,593,'Choose a tab'),
   (1789,824,565,'Divider'),
   (1829,972,484,'NOAA field'),
   (1830,972,484,'Illustration')]),
 ('name',[
   (1937,314,959,'Pause'),
   (1972,931,419,'Crooked tips'),
   (2018,1390,914,'Reveal'),
   (2050,1458,980,'Crossota'),
   (2150,958,448,'Screenshot action'),
   (2175,1403,564,'Native choices')]),
 ('clipboard',[
   (2181,1266,846,'Crosshair'),
   (2224,847,428,'Dimensions'),
   (2265,963,506,'Square'),
   (2361,983,668,'Copy'),
   (2367,983,667,'Notebook favicon'),
   (2398,858,546,'Dive log')]),
 ('map',[
   (2456,512,619,'Bathymetry'),
   (2481,1169,439,'Paste'),
   (2485,1314,391,'Plate'),
   (2489,731,537,'Route'),
   (2544,1344,380,'Canals'),
   (2616,960,540,'Last chord')])
)
PLAN=tuple(chain.from_iterable(items for _,items in SHEETS))
DIMS=(672,294)
RUSH_DIMS=(448,236)
MOBILE=(360,203)
RGB709='scale=in_color_matrix=bt709:in_range=tv:out_range=full:flags=accurate_rnd+full_chroma_int+bicubic,format=rgb24'
MATTE='#241F2C'
TYPE='#FFFBFE'
def box_at(x,y,dims=DIMS):
    width,height=dims
    x=min(W-width,max(0,int(x)-width//2))
    y=min(H-height,max(0,int(y)-height//2))
    return (x,y,x+width,y+height)
def imprint(canvas,text,x,y,large=False):
    draw=ImageDraw.Draw(canvas)
    face=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',17 if large else 15)
    draw.text((x,y),text,font=face,fill=TYPE,anchor='lm')
def micro(im):
    return im.resize(MOBILE,resample=Image.Resampling.LANCZOS)
def decode(path,frames,base=0):
    """Select by frame index, independently of seek and PTS rounding."""
    if not frames:return
    assert path.is_file(),path
    indices=sorted(set(frames))
    assert min(indices)>=base
    test='select='+'+'.join('eq(n\\,'+str(n-base)+')' for n in indices)
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',str(path),'-an',
         '-filter_threads','1','-vf',test+','+RGB709,'-fps_mode','passthrough',
         '-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    proc=sp.Popen(cmd,stdout=sp.PIPE)
    try:
        for i,k in enumerate(indices):
            if i%6==0:guard.budget(ROOT,10)
            raw=proc.stdout.read(W*H*3)
            if len(raw)!=W*H*3:raise EOFError(f'Short decode at frame {k} in {path.name}')
            yield k,Image.frombytes('RGB',(W,H),raw)
        if proc.stdout.read(1):raise ValueError('Unexpected additional frame')
        if proc.wait():raise RuntimeError('Decode failed')
    finally:
        proc.stdout.close()
        proc.wait()
def negative(marks,names=None):
    """Decode consecutive cache files individually to avoid concatenation drift."""
    for name,a,b in REELS:
        if names is not None and name not in names:continue
        frames=[k for k in marks if a<=k<b]
        yield from decode(expected(name),frames,a)
def absolute_error(source,deliver):
    """Descriptive differences after identical decode. No model or quality threshold."""
    a=np.asarray(source).astype(np.int16)
    b=np.asarray(deliver).astype(np.int16)
    d=np.abs(a-b)
    return dict(mean=round(float(d.mean()),3),p99=int(np.percentile(d,99)),peak=int(d.max()))
def blank_sheet():
    width=360+DIMS[0]*2+16*4
    page=Image.new('RGB',(width,36+6*(DIMS[1]+16)),MATTE)
    imprint(page,'Delivered frame   ·   360 px',16,19,True)
    imprint(page,'Input to H.264   ·   1×',392,19,True)
    imprint(page,'Delivered frame   ·   1×',408+DIMS[0],19,True)
    return page
def handoffs(path,marks,out):
    """Same native crop to either side of each cut. Never recenter between frames."""
    import registration
    rows=[row for row in registration.authored() if row['subject']!='Pointer at the same edit']
    rows.insert(3,dict(subject='Live specimen to field plate',frames=(1829,1830),before_xy=(972,484)))
    captures={}
    sheet=Image.new('RGB',(1164,1632),MATTE)
    for i,rec in enumerate(rows):
        x,y=map(round,rec['before_xy'])
        l=min(1920-580,max(0,x-290))
        top=min(1080-238,max(0,y-119))
        crop=(l,top,l+580,top+238)
        a,b=rec['frames']
        captures[a]=(crop,0,i*272)
        captures[b]=(crop,584,i*272)
        imprint(sheet,f'{a:04d}  /  {b:04d}     {rec["subject"]}',10,i*272+253)
    for k,img in decode(path,sorted(set(marks)|set(captures))):
        if k in captures:
            crop,x,y=captures[k]
            sheet.paste(img.crop(crop),(x,y))
        if k in marks:yield k,img
    sheet.save(out/'handoffs.png',compress_level=2)
def compare(path):
    guard.budget(ROOT,10)
    path=ROOT/path
    assert path.is_file()
    out=ROOT/'review'/'optics'
    out.mkdir(exist_ok=True,parents=True)
    records=[]
    stamp=now()
    marks=[k for k,*_ in PLAN]
    assert marks==sorted(set(marks))
    pairs=zip(negative(marks),handoffs(path,marks,out),strict=True)
    for name,rows in SHEETS:
        page=blank_sheet()
        for row,(k,x,y,label) in enumerate(rows):
            (u,source),(v,deliver)=next(pairs)
            assert k==u==v
            box=box_at(x,y)
            left,right=source.crop(box),deliver.crop(box)
            thumb=micro(deliver)
            top=36+row*(DIMS[1]+16)
            page.paste(left,(392,top))
            page.paste(right,(408+DIMS[0],top))
            page.paste(thumb,(16,top+28))
            imprint(page,f'{k:04d}    {label}',16,top+252)
            records.append(dict(frame=k,crop=box,label=label,
                native_rgb_abs=absolute_error(left,right),
                whole_small_rgb_abs=absolute_error(micro(source),thumb)))
        page.save(out/(name+'.png'),compress_level=2)
        print('H.264 comparison',name,flush=True)
    if next(pairs,None) is not None:raise ValueError('Additional frame')
    summary=dict(start=stamp,end=now(),source='Losslessly coded 4:2:0 YUV input to the final encode',
                 file=path.name,sha256=sha(path),decoder=RGB709,
                 small_view=[*MOBILE,'Lanczos'],native_crop=DIMS,
                 measurement='Mean, 99th percentile and maximum absolute 8-bit RGB channel error after identical Rec. 709 decode. Selected frames only.',frames=records)
    (out/'measurements.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    worst=max(records,key=lambda r:r['native_rgb_abs']['mean'])
    print('Highest selected mean RGB error',worst,flush=True)
    return summary
def rushes(part):
    """Workprint from the actual native reels, before final compression."""
    keep=TICKETS[part]
    frames={k:(x,y,label) for k,x,y,label in PLAN if any(REEL[name][0]<=k<REEL[name][1] for name in keep)}
    if not frames:return
    base=ROOT/'style'
    base.mkdir(exist_ok=True)
    page=None
    for i,(k,img) in enumerate(negative(frames,keep)):
        if i%10==0:page=Image.new('RGB',(1664,1306),MATTE)
        col=i%2;row=i%10//2
        origin=832*col+8;top=260*row+8
        x,y,label=frames[k]
        page.paste(micro(img),(origin,top))
        page.paste(img.crop(box_at(x,y,RUSH_DIMS)),(origin+368,top))
        imprint(page,f'{k:04d}    {label}',origin,top+223)
        if (i%10)==9 or i==len(frames)-1:
            target=base/f'native-{part+1}-{i//10+1}.png'
            page.crop((0,0,page.width,top+249)).save(target,compress_level=2)
            print(target,flush=True)
    assert i==len(frames)-1
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--compare',type=str)
    a.add_argument('--rushes',type=int,nargs='+',choices=(1,2,3))
    a.add_argument('--reel',type=str,nargs='+',choices=REEL.keys())
    a.add_argument('--after',type=int,choices=(1,2,3))
    arg=a.parse_args()
    if arg.rushes:
        if 1 in arg.rushes:
            import level
            level.drift()
        for part in arg.rushes:rushes(part-1)
    if arg.reel:reels(arg.reel)
    if arg.after:rushes(arg.after-1)
    if arg.compare:compare(arg.compare)
