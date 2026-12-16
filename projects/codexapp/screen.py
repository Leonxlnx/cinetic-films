"""Inspect the actual program after muxing. Decode in presentation order, check every
60 Hz position, collect stills at the specified cuts, and evaluate the AAC directly.
"""
from media import *
from build import fingerprint
from studio import np,Image,ImageDraw,font
import tempfile
HERO=45
DIALOGUE=(0,45,91,157,191,219,
  248,284,316,344,374,418,
  474,521,543,573,626,650,
  669,713,749,806,852,916,
  947,964,989,1040,1081,1128,
  1186,1240,1317,1364,1409,1444,
  1498,1543,1574,1621,1654,1712,
  1788,1838,1906,1937,1978,2015,
  2044,2075,2116,2178,2211,2265,
  2304,2396,2478,2503,2559,2699)
STORY=(45,131,209,248,316,
       375,475,547,575,635,
       674,753,867,964,1022,
       1121,1268,1418,1499,1625,
       1671,1819,1937,1998,2075,
       2173,2292,2402,2480,2598)
GESTURES=(17,61,79,177,183,206,
   229,254,272,298,326,337,
   349,358,377,394,411,442,
   467,529,534,541,552,604,
   615,627,638,644,651,661,
   682,711,724,805,824,844,
   906,938,950,960,973,990,
   1039,1046,1059,1073,1151,1178,
   1185,1208,1277,1353,1384,1402,
   1420,1435,1461,1542,1543,1568,
   1604,1636,1663,1694,1757,1786,
   1834,1863,1893,1928,1937,1948,
   1976,2004,2028,2046,2089,2131,
   2155,2196,2211,2227,2244,2272,
   2318,2349,2365,2439,2466,2486,
   2499,2521,2551,2561,2586,2598)
def rack(frames,width,cols):
    h=width*9//16
    rows=(len(frames)+cols-1)//cols
    out=Image.new('RGB',(cols*width,rows*(h+20)),'#191a21')
    pen=ImageDraw.Draw(out)
    face=font(11)
    lookup={f:i for i,f in enumerate(frames)}
    def update(f,pic):
        if f not in lookup:return
        x=(lookup[f]%cols)*width
        y=(lookup[f]//cols)*(h+20)
        out.paste(pic.resize((width,h),Image.Resampling.LANCZOS),(x,y))
        pen.text((x+8,y+h+3),f'{f:04d}      {f/60.:.2f} s',fill='#fdfdff',font=face)
    return out,update
def touchboard(rows,width=364,height=191,columns=3):
    nr=(len(rows)+columns-1)//columns
    out=Image.new('RGB',(width*columns,(height+19)*nr),'#191a21')
    p=ImageDraw.Draw(out)
    face=font(11)
    def update(f,pic):
        scale=pic.width/1920.
        for i,row in enumerate(rows):
            if row[0]!=f:continue
            u,v=row[1:]
            uv=(round(scale*u),round(scale*v))
            x=min(pic.width-width,max(0,uv[0]-width//2))
            y=min(pic.height-height,max(0,uv[1]-height//2))
            tile=pic.crop((x,y,x+width,y+height))
            cx,cy=i%columns*width,i//columns*(height+19)
            out.paste(tile,(cx,cy))
            p.text((cx+8,cy+height+2),f'{f:04d}  •  {u}, {v}',fill='white',font=face)
    return out,update
def discrete(rows,cutoff):
    starts=[]
    start=None
    for i,r in enumerate([*rows,{'YDIF':255}]):
        if r['YDIF']<=cutoff and start is None:start=i
        elif r['YDIF']>cutoff and start is not None:
            if i-start>=6:starts.append([start,i-1])
            start=None
    return starts
def signal_report(path):
    rows=[]
    wanted={'YAVG','YMIN','YMAX','YDIF','UDIF','VDIF','UAVG','VAVG'}
    for l in path.read_text('utf8').splitlines():
        if l.startswith('frame:'):
            fields=re.search(r'^frame:(\d+)\s+pts:([-\d]+)\s+pts_time:([^\s]+)',l)
            if fields is None:raise ValueError(l)
            frame=int(fields.group(1))
            assert frame==len(rows)
            q=dict(frame=frame,pts=int(fields.group(2)),time=float(fields.group(3)))
            assert abs(q['time']-frame/FPS)<.001
            rows.append(q)
        elif l.startswith('lavfi.signalstats.'):
            k,v=l[18:].split('=',1)
            if k in wanted:rows[-1][k]=float(v)
    assert len(rows)==POSITIONS,len(rows)
    ts=[p['pts']for p in rows]
    assert ts[0]==0 and len(set(b-a for a,b in zip(ts,ts[1:])))==1
    assert all(wanted<=row.keys()for row in rows),rows[0]
    black=[k['frame']for k in rows if k['YMAX']<29.]
    assert not black,black
    peaks=sorted(rows,key=lambda a:-a['YDIF'])[:10]
    return dict(count=len(rows),first=rows[0],last=rows[-1],clock_step=ts[1],black=black,
      extrema={key:[min(p[key]for p in rows),max(p[key]for p in rows)]for key in wanted},
      unchanged=discrete(rows,.0),quiet=discrete(rows,.026),
      strongest=[[p['frame'],p['YDIF']]for p in peaks],
      average_jumps=sorted([[a['frame'],round(abs(a['YAVG']-b['YAVG']),3)]
                     for a,b in zip(rows[1:],rows[:-1])],key=lambda p:-p[1])[:10],
      tail_mean_luma_change=float(np.mean([i['YDIF']for i in rows[2599:]])))
def captions():
    # Keep the real decoded pixels, including any defocus at the reading boundaries.
    # Prior isolated stills supply only rough vertical framing for the crops.
    n=load(H/'edit.json')
    text=[v for v in n if v.get('line')]
    guide=SEE/'reads-hd.json'
    anchors={}
    if guide.exists():
        for record in load(guide):
            for p in record['samples']:
                if 'box' in p:
                    _,t,_,b=p['box']
                    anchors[p['frame']]=round((t+b)*.5)
    w=390; h=219; view=86
    sheet=Image.new('RGB',(3*w,(view+17)*len(text)),'#20202a')
    draw=ImageDraw.Draw(sheet)
    face=font(11)
    request={}
    for i,rec in enumerate(text):
        a,b=rec['readable'],rec['read_until']-1
        for j,f in enumerate((a,round((a+b)*.5),b)):
            frame_y=anchors.get(f,110)
            if rec['role']=='detail':frame_y=110
            crop_y=min(h-view,max(0,frame_y-view//2))
            request[f]=(j*w,i*(view+17),crop_y)
    def place(f,pic):
        if f not in request:return
        x,y,v=request[f]
        small=pic.resize((w,h),Image.Resampling.LANCZOS)
        sheet.paste(small.crop((0,v,w,v+view)),(x,y))
        draw.text((x+5,y+view+1),f'{f}   {f/60.:.3f}s',font=face,fill='white')
    return (sheet,place),list(request)

def pictures(target,master=False):
    path=H/(target+'.mp4')
    receipt=load(V/(target+'-receipt.json'))
    assert receipt['clock']['sha256']==sign(path),'Movie and original receipt differ'
    clock=receipt['clock']['checks']
    width=clock['video.width'];height=clock['video.height']
    details=load(H/'details.json')
    markers=receipt['markers']
    words,rests=captions()
    rows=sorted({*rests,*DIALOGUE,*STORY,*GESTURES,HERO,*(r[0]for r in details),*map(int,markers)})
    assert rows[-1]==2699 and rows[0]==0
    snapshots=rack(STORY,352,5)
    narrative=rack(DIALOGUE,304,6)
    motion=rack(GESTURES,256,6)
    detail=touchboard(details)
    sig=V/(target+'-cadence.txt')
    expr='+'.join(f'eq(n,{i})'for i in rows)
    # The signal branch consumes every decoded input regardless of the select operation.
    graph=(f'[0:v]split=2[s][p];'
        f'[s]scale=320:180:flags=area,signalstats,metadata=mode=print:file={here(sig)},nullsink;'
        f"[p]select='{expr}',scale=in_range=tv:out_range=full:in_color_matrix=bt709:"
        f'flags=lanczos+accurate_rnd+full_chroma_int,format=rgb24[plates]')
    cmd=FFMPEG+['-xerror','-err_detect','explode','-i',here(path),'-an','-sn','-dn',
         '-filter_complex',graph,'-map','[plates]','-fps_mode','passthrough',
         '-c:v','rawvideo','-threads:v','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    log=V/(target+'-decode.log')
    count=width*height*3
    comparison=[]
    still={}
    with log.open('wb') as err:
        proc=subprocess.Popen(cmd,cwd=H,stdout=subprocess.PIPE,stderr=err,bufsize=2**20)
        try:
            for f in rows:
                room()
                data=proc.stdout.read(count)
                if len(data)!=count:raise EOFError((target,f,len(data),log.read_text('utf8','replace')[-1000:]))
                img=Image.frombytes('RGB',(width,height),data)
                for out,place in (snapshots,narrative,motion,detail,words):place(f,img)
                if f in (HERO,964,2075,2598):
                    file=(H/'poster.jpg') if f==HERO and master else V/(target+f'-{f:04d}.jpg')
                    img.save(file,quality=97,subsampling=0)
                    still[str(f)]=dict(source=here(file),sha256=sign(file))
                if str(f)in markers:
                    ref=markers[str(f)]
                    seen=fingerprint(data)
                    miss=[round(b-a,5)for a,b in zip(ref['rgb_mean'],seen['rgb_mean'])]
                    comparison.append(dict(frame=f,delta=miss,seen=seen['rgb_mean'],pre=ref['rgb_mean']))
            assert proc.stdout.read(1)==b''
            ret=proc.wait()
            assert ret==0,(ret,log.read_text('utf8','replace')[-1000:])
        except BaseException:
            if proc.poll()is None:proc.kill()
            proc.wait()
            raise
    for key,board in [('contact',snapshots),('narrative',narrative),('gestures',motion),('details',detail),('read',words)]:
        board[0].save(V/(target+'-'+key+'.jpg'),quality=94,subsampling=0)
    print('contact sheet',here(V/(target+'-contact.jpg')),flush=True)
    records=dict(source=path.name,sha256=sign(path),still=still,signal=signal_report(sig),
                 marker_check=comparison,stamp=stamp())
    records['worst_mean_channel_delta']=max(abs(v)for p in comparison for v in p['delta'])
    print('max channel avg delta',records['worst_mean_channel_delta'],'long quiet positions',records['signal']['quiet'],flush=True)
    save(V/(target+'-inspection.json'),records)
    assert records['worst_mean_channel_delta']<4.
    return records
def inspect_movie(target):
    final=target=='final'
    room()
    t=time.perf_counter()
    report=pictures(target,final)
    from cuecheck import inspect
    source=H/(target+'.mp4')
    read=inspect(H,source,final)
    count=sum(q['evidence']=='match'for q in read['events'])
    assert len(read['events'])==len(load(H/'cues.json'))
    assert -15.<=read['audio']['loudness']<=-14.
    assert read['audio']['true_peak']<=-1.2
    print('checks',target,'time',round(time.perf_counter()-t,1),'sec','direct',count,
          'LUFS',read['audio']['loudness'],'dBTP',read['audio']['true_peak'],flush=True)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('target',choices=('preview','final'))
    inspect_movie(parser.parse_args().target)
